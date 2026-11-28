from datetime import datetime
from uuid import uuid4
import pandas as pd
from services.database import read,append,execute

def product_key(kind, owner, entity, product):
 return '|'.join(str(x or '').strip() for x in (kind,owner,entity,product))

def products():
 rows=[]
 for _,r in read('cuentas').iterrows():
  rows.append({'producto_tipo':'cuenta','propietario':r.get('propietario',''),'entidad':r.get('entidad',''),'producto':r.get('nombre',''),'moneda':r.get('moneda','COP'),'naturaleza':'pasivo' if 'crédito' in str(r.get('tipo','')).lower() or 'credito' in str(r.get('tipo','')).lower() else 'activo'})
 for _,r in read('inversiones').iterrows():
  rows.append({'producto_tipo':'inversion','propietario':r.get('propietario',''),'entidad':r.get('entidad',''),'producto':r.get('portafolio',''),'moneda':'COP','naturaleza':'inversion'})
 out=pd.DataFrame(rows)
 if not out.empty:out['producto_clave']=out.apply(lambda r:product_key(r.producto_tipo,r.propietario,r.entidad,r.producto),axis=1)
 return out

def checkpoints(key=None):
 d=read('puntos_saldo')
 if key and not d.empty:d=d[d.producto_clave==key]
 if not d.empty:d=d.sort_values(['fecha','hora','fecha_registro'])
 return d

def _movements_for(product, start_date=None, end_date=None):
 m=read('movimientos')
 if m.empty:return m
 m=m[m.estado.isin(['confirmado','conciliado'])].copy()
 m=m[(m.cuenta.astype(str)==str(product))|(m.cuenta_destino.astype(str)==str(product))]
 m['fecha_dt']=pd.to_datetime(m.fecha_normalizada,errors='coerce')
 if start_date:m=m[m.fecha_dt.dt.date>=pd.Timestamp(start_date).date()]
 if end_date:m=m[m.fecha_dt.dt.date<=pd.Timestamp(end_date).date()]
 return m

def signed_effect(row, product, nature='activo'):
 value=float(row.get('valor') or 0)
 if str(row.get('cuenta_destino',''))==str(product) and str(row.get('tipo',''))=='transferencia':value=abs(value)
 if nature=='pasivo':value=-value
 return value

def expected_balance(key, product, nature, date, same_day_default='incluido_en_saldo'):
 prior=checkpoints(key)
 prior=prior[pd.to_datetime(prior.fecha,errors='coerce').dt.date<pd.Timestamp(date).date()] if not prior.empty else prior
 if prior.empty:return None,0.0,None
 anchor=prior.iloc[-1];moves=_movements_for(product,anchor.fecha,date);orders=read('orden_eventos_saldo')
 total=0.0;anchor_date=pd.Timestamp(anchor.fecha).date();target_date=pd.Timestamp(date).date()
 for _,r in moves.iterrows():
  movement_date=pd.Timestamp(r.fecha_dt).date()
  if movement_date==anchor_date:
   saved=orders[(orders.punto_saldo_id==anchor.id)&(orders.movimiento_id==r.id)] if not orders.empty else pd.DataFrame()
   relation=saved.iloc[-1].relacion_corte if not saved.empty else ('posterior_al_saldo' if anchor.tipo_corte=='apertura' else 'incluido_en_saldo' if anchor.tipo_corte=='cierre' else 'orden_pendiente')
   if relation!='posterior_al_saldo':continue
  if movement_date==target_date and same_day_default in ('apertura','posterior_al_saldo'):continue
  if movement_date==target_date and same_day_default in ('hora_desconocida','instantaneo'):
   continue
  total+=signed_effect(r,product,nature)
 return float(anchor.saldo_informado)+total,total,anchor.id

def save_checkpoints(rows):
 saved=[]
 for row in rows:
  key=product_key(row['producto_tipo'],row.get('propietario'),row.get('entidad'),row['producto'])
  expected,net,anchor=expected_balance(key,row['producto'],row.get('naturaleza','activo'),row['fecha'],row.get('tipo_corte','cierre'))
  informed=float(row['saldo_informado'])
  difference=0.0 if expected is None else informed-expected
  pct=None if expected in (None,0) else difference/abs(expected)*100
  point_id='SAL-'+uuid4().hex[:12]
  item={'id':point_id,'producto_tipo':row['producto_tipo'],'producto_clave':key,'propietario':row.get('propietario',''),'entidad':row.get('entidad',''),'producto':row['producto'],'moneda':row.get('moneda','COP'),'fecha':str(row['fecha']),'hora':str(row.get('hora','')),'tipo_corte':row.get('tipo_corte','cierre'),'fuente':row.get('fuente','Manual'),'calidad':row.get('calidad','Confirmado'),'saldo_informado':informed,'saldo_esperado':expected,'diferencia':difference,'diferencia_porcentual':pct,'estado_conciliacion':'conciliado' if abs(difference)<0.01 else 'pendiente','causa':'','observaciones':row.get('observaciones',''),'fecha_registro':datetime.now().isoformat(timespec='seconds')}
  append('puntos_saldo',pd.DataFrame([item]),ignore=False)
  if abs(difference)>=0.01:
   append('conciliaciones_saldo',pd.DataFrame([{'id':'CON-'+uuid4().hex[:12],'punto_saldo_id':point_id,'producto_clave':key,'fecha':str(row['fecha']),'diferencia_inicial':difference,'diferencia_pendiente':difference,'estado':'pendiente','causa':'','observaciones':'','fecha_resolucion':None,'movimiento_resolucion_id':None}]),ignore=False)
  saved.append(item)
 return pd.DataFrame(saved)

def same_day_pending():
 p=checkpoints();m=read('movimientos')
 if p.empty or m.empty:return pd.DataFrame()
 rows=[]
 for _,point in p.iterrows():
  same=m[(m.fecha_normalizada.astype(str)==str(point.fecha))&((m.cuenta.astype(str)==str(point.producto))|(m.cuenta_destino.astype(str)==str(point.producto)))]
  for _,mov in same.iterrows():
   rows.append({'punto_saldo_id':point.id,'movimiento_id':mov.id,'fecha':point.fecha,'producto':point.producto,'descripcion':mov.descripcion,'valor':mov.valor,'relacion_corte':'orden_pendiente','orden_dia':None,'observaciones':''})
 existing=read('orden_eventos_saldo')
 out=pd.DataFrame(rows)
 if not out.empty and not existing.empty:
  out=out.merge(existing[['punto_saldo_id','movimiento_id','relacion_corte','orden_dia','observaciones']],on=['punto_saldo_id','movimiento_id'],how='left',suffixes=('','_guardado'))
  for c in ['relacion_corte','orden_dia','observaciones']:
   out[c]=out[c+'_guardado'].combine_first(out[c]);out=out.drop(columns=[c+'_guardado'])
 return out

def save_event_order(frame):
 if frame is None:return
 for _,r in frame.iterrows():
  execute('INSERT OR REPLACE INTO orden_eventos_saldo(punto_saldo_id,movimiento_id,fecha,relacion_corte,orden_dia,observaciones) VALUES(?,?,?,?,?,?)',(r.punto_saldo_id,r.movimiento_id,str(r.fecha),r.relacion_corte,None if pd.isna(r.orden_dia) else int(r.orden_dia),r.observaciones))

def reconciliation_history():
 return read('conciliaciones_saldo')
