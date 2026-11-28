import datetime
import pandas as pd
from services.database import read
from services.reconciliation_service import product_key,expected_balance,checkpoints

def balances():
 c=read('cuentas');m=read('movimientos');confirmed=m[m.estado.isin(['confirmado','conciliado'])] if not m.empty else m
 if c.empty:return c
 rows=[]
 tomorrow=(datetime.date.today()+datetime.timedelta(days=1)).isoformat()
 for _,r in c.iterrows():
  item=r.to_dict();key=product_key('cuenta',r.get('propietario'),r.get('entidad'),r.get('nombre'));points=checkpoints(key)
  if not points.empty:
   latest=points.iloc[-1];nature='pasivo' if 'crédito' in str(r.get('tipo','')).lower() or 'credito' in str(r.get('tipo','')).lower() else 'activo'
   calculated,net,_=expected_balance(key,r.get('nombre'),nature,tomorrow,'cierre');item.update({'saldo_base':latest.saldo_informado,'fecha_saldo_base':latest.fecha,'movimiento_neto':net,'saldo_calculado':calculated,'origen_saldo':'Último punto de control'})
  else:
   account_moves=confirmed[confirmed.cuenta.astype(str)==str(r.get('nombre'))] if not confirmed.empty else confirmed
   cutoff=pd.to_datetime(r.get('fecha_saldo'),errors='coerce')
   if not account_moves.empty and not pd.isna(cutoff):account_moves=account_moves[pd.to_datetime(account_moves.fecha_normalizada,errors='coerce')>cutoff]
   net=account_moves.valor.sum() if not account_moves.empty else 0;item.update({'saldo_base':r.get('saldo_inicial'),'fecha_saldo_base':r.get('fecha_saldo'),'movimiento_neto':net,'saldo_calculado':(float(r.get('saldo_inicial') or 0)+net),'origen_saldo':'Configuración inicial'})
  rows.append(item)
 return pd.DataFrame(rows)

def budget_tracking():
 b=read('presupuestos');m=read('movimientos');confirmed=m[m.estado.isin(['confirmado','conciliado'])] if not m.empty else m
 if b.empty:return b
 rows=[]
 for _,r in b.iterrows():
  z=confirmed[(confirmed.categoria==r.categoria)|(confirmed.subcategoria==r.subcategoria)] if not confirmed.empty else confirmed
  actual=z[z.valor>0].valor.sum() if r.tipo=='Ingreso' else -z[(z.valor<0)&(~z.tipo.isin(['transferencia','pago_compra']))].valor.sum() if not z.empty else 0;budget=float(r.presupuesto_mensual or 0);rows.append({**r.to_dict(),'ejecutado':actual,'disponible':budget-actual,'cumplimiento':actual/budget if budget else 0})
 return pd.DataFrame(rows)
