import pandas as pd,calendar
from datetime import date
from services.database import read
def periods(count=6,start=None):
 start=start or date.today();out=[];y,m=start.year,start.month
 while len(out)<count:
  for a,b in [(1,15),(16,calendar.monthrange(y,m)[1])]:
   s=date(y,m,a);e=date(y,m,b)
   if e>=start:out.append((s,e,f'{s:%Y-%m-%d} a {e:%Y-%m-%d}'))
   if len(out)>=count:break
  m+=1
  if m==13:y+=1;m=1
 return out
def occurs(row,start,index):
 f=str(row.frecuencia);q=str(row.quincena);first=start.day==1
 if f=='Quincenal':return q in ('Ambas','', 'nan') or (q=='Primera' and first) or (q=='Segunda' and not first)
 if f=='Mensual':return (q in ('Ambas','Primera','', 'nan') and first) or q=='Segunda' and not first
 mult={'Bimensual':4,'Trimestral':6,'Semestral':12,'Anual':24}.get(f)
 return mult is not None and index%mult==0 and first
def project(count=6):
 rules=read('reglas_flujo');moves=read('movimientos');rows=[]
 for idx,(s,e,label) in enumerate(periods(count)):
  inc=exp=0
  for _,r in rules.iterrows():
   if not r.activo or pd.isna(r.valor_esperado):continue
   if occurs(r,s,idx):
    v=float(r.valor_esperado);v=v/2 if str(r.frecuencia)=='Mensual' and str(r.quincena)=='Ambas' else v
    inc+=v if r.naturaleza=='Ingreso' else 0;exp+=v if r.naturaleza!='Ingreso' else 0
  real_in=real_out=0
  if not moves.empty:
   d=pd.to_datetime(moves.fecha_normalizada,errors='coerce');sel=moves[(d.dt.date>=s)&(d.dt.date<=e)]
   real_in=sel.loc[sel.valor>0,'valor'].sum();real_out=-sel.loc[(sel.valor<0)&(~sel.tipo.isin(['transferencia','pago_compra'])),'valor'].sum()
  rows.append({'periodo':label,'inicio':s,'fin':e,'ingresos_esperados':inc,'gastos_esperados':exp,'ingresos_reales':real_in,'gastos_reales':real_out,'flujo_proyectado':inc-exp,'flujo_real':real_in-real_out})
 d=pd.DataFrame(rows);d['flujo_acumulado_proyectado']=d.flujo_proyectado.cumsum();return d
