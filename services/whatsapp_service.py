from uuid import uuid4
import hashlib,pandas as pd
from services.date_service import normalize
def number(x):
 try:return float(str(x).replace('$','').replace(' ','').replace(',','.'))
 except:return 0
def parse_simple(text):
 out=[];errors=[]
 for no,line in enumerate(text.splitlines(),1):
  if not line.strip().startswith('#'):continue
  p=[x.strip() for x in line.split('|')];head=p[0].split();tag=head[0].upper();date=head[1] if len(head)>1 else ''
  try:
   if tag in ('#GASTO','#INGRESO','#REEMBOLSO') and len(p)>=7:account,val,cat,sub,desc,person=p[1:7];entity=p[7] if len(p)>7 else '';v=abs(number(val))*(-1 if tag=='#GASTO' else 1);typ={'#GASTO':'gasto','#INGRESO':'ingreso','#REEMBOLSO':'ingreso'}[tag];state='confirmado' if tag!='#REEMBOLSO' else 'pendiente_conciliacion';dst=''
   elif tag=='#TRANSFERENCIA' and len(p)>=5:account,dst,val,desc=p[1:5];person=p[5] if len(p)>5 else '';entity='WhatsApp';cat='Transferencias';sub='Interna';v=-abs(number(val));typ='transferencia';state='pendiente_transferencia'
   else:raise ValueError('Estructura no reconocida')
   nd=normalize(date,2000)
   if not nd or not v:raise ValueError('Fecha o valor inválido')
   hs=hashlib.sha256(f'{date}|{typ}|{account}|{v}|{desc}|{person}'.encode()).hexdigest();out.append({'id':'WA-'+uuid4().hex[:10],'documento_id':'WHATSAPP','hash_registro':hs,'fecha_original':date,'fecha_normalizada':nd,'descripcion':desc,'cuenta':account,'cuenta_destino':dst,'propietario':person,'entidad':entity,'valor':v,'saldo':0,'tipo':typ,'categoria':cat,'subcategoria':sub,'estado':state,'observaciones':line,'origen':'WhatsApp'})
  except Exception as e:errors.append({'linea':no,'texto':line,'error':str(e)})
 return pd.DataFrame(out),pd.DataFrame(errors)
