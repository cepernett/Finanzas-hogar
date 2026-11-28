from uuid import uuid4
import pandas as pd,sqlite3
from services.database import connect,read
def number(x):
 try:
  s=str(x).replace('$','').replace(' ','').strip()
  if ',' in s and '.' in s:s=s.replace(',','') if s.rfind('.')>s.rfind(',') else s.replace('.','').replace(',','.')
  elif ',' in s:s=s.replace(',','.')
  return float(s)
 except:return 0.0
def parse(text):
 buy=None;items=[];payments=[];errors=[]
 for no,line in enumerate(text.splitlines(),1):
  if not line.strip().startswith('#'):continue
  p=[x.strip() for x in line.split('|')];h=p[0].split(maxsplit=1);tag=h[0].upper();rid=h[1] if len(h)>1 else ''
  try:
   if tag=='#COMPRA' and len(p)>=8:buy={'id':rid,'fecha':p[1],'comercio':p[2],'total':number(p[3]),'persona':p[4],'categoria':p[5],'subcategoria':p[6],'factura':p[7]}
   elif tag=='#PRODUCTO' and len(p)>=12:items.append({'seleccionar':False,'pid':rid,'categoria':p[1],'subcategoria':p[2],'producto':p[3],'marca':p[4],'presentacion':p[5],'cantidad':number(p[6]),'unidad':p[7],'precio':number(p[8]),'descuento':number(p[9]),'impuesto':number(p[10]),'total_linea':number(p[11]),'incluir':True})
   elif tag=='#PAGO' and len(p)>=3:payments.append({'pid':rid,'cuenta':p[1],'valor':number(p[2]),'estado':'pendiente_conciliacion'})
   else:raise ValueError('Número de campos inesperado para '+tag)
  except Exception as e:errors.append(f'Línea {no}: {e}')
 if not buy:errors.append('Falta una línea #COMPRA.')
 if not items:errors.append('Falta al menos una línea #PRODUCTO.')
 if not payments:errors.append('Falta al menos una línea #PAGO.')
 if errors:return None,errors
 ids={buy['id']}|{x['pid'] for x in items}|{x['pid'] for x in payments}
 if len(ids)!=1:return None,['Los identificadores de COMPRA, PRODUCTO y PAGO no coinciden.']
 return {'purchase':buy,'items':pd.DataFrame(items),'payments':pd.DataFrame(payments)},[]
def recalculate(pkg):
 line=pd.to_numeric(pkg['items'].total_linea,errors='coerce').fillna(0).sum();invoice=number(pkg['purchase']['total']);pay=pd.to_numeric(pkg['payments'].valor,errors='coerce').fillna(0).sum();return {'items':len(pkg['items']),'line_total':line,'invoice_total':invoice,'payment_total':pay,'difference':round(invoice-line,2),'payment_difference':round(invoice-pay,2),'tax_included':abs(invoice-line)<=1,'reported_tax':pd.to_numeric(pkg['items'].impuesto,errors='coerce').fillna(0).sum()}
def duplicate_info(cid):
 d=read('compras');x=d[d.id==cid]
 return None if x.empty else x.iloc[0].to_dict()
def save(pkg,mode='cancel'):
 summary=recalculate(pkg);cid=pkg['purchase']['id'];existing=duplicate_info(cid)
 if existing and mode=='cancel':return False,'DUPLICATE',existing
 if existing and mode=='new_id':
  base=cid;i=2
  while duplicate_info(f'{base}-{i:02d}'):i+=1
  cid=f'{base}-{i:02d}';pkg['purchase']['id']=cid;pkg['items']['pid']=cid;pkg['payments']['pid']=cid
 c=connect()
 try:
  c.execute('BEGIN')
  if existing and mode=='replace':c.execute('DELETE FROM compra_items WHERE compra_id=?',(cid,));c.execute('DELETE FROM pagos_compra WHERE compra_id=?',(cid,));c.execute('DELETE FROM compras WHERE id=?',(cid,))
  p=pkg['purchase'];c.execute('INSERT INTO compras(id,fecha,comercio,numero_factura,persona,categoria,subcategoria,total_factura,total_items,diferencia,estado,observaciones) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)',(cid,p['fecha'],p['comercio'],p['factura'],p['persona'],p['categoria'],p['subcategoria'],summary['invoice_total'],summary['line_total'],summary['difference'],'pendiente_conciliacion','Impuestos incluidos' if summary['tax_included'] else 'Revisar diferencia'))
  sql='INSERT INTO compra_items(id,compra_id,seleccionar,categoria,subcategoria,producto_original,producto_normalizado,marca,presentacion,cantidad,unidad,precio_unitario,descuento,impuesto,total_linea,incluir) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)'
  for _,r in pkg['items'].iterrows():c.execute(sql,('IT-'+uuid4().hex[:10],cid,0,r.categoria,r.subcategoria,r.producto,'',r.marca,r.presentacion,r.cantidad,r.unidad,r.precio,r.descuento,r.impuesto,r.total_linea,1 if r.incluir else 0))
  for _,r in pkg['payments'].iterrows():c.execute('INSERT INTO pagos_compra(id,compra_id,cuenta,valor,movimiento_id,estado) VALUES(?,?,?,?,?,?)',('PAY-'+uuid4().hex[:10],cid,r.cuenta,r.valor,'',r.estado))
  c.commit();return True,'SAVED',{'id':cid,'summary':summary}
 except Exception as e:c.rollback();return False,'ERROR',{'message':str(e),'guidance':'Revise que todos los campos numéricos sean válidos, que exista una compra, al menos un producto y un pago. Si el ID ya existe, use Reemplazar o Generar ID nuevo.'}
 finally:c.close()
