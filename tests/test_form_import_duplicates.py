import sys
from pathlib import Path
import pandas as pd
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from services.database import init,read,replace,connect
from services.form_service import import_form
init()
columns=['Activo','Propietario','Entidad','Cuenta o producto','Tipo','Naturaleza','Saldo inicial / deuda','Fecha saldo','Moneda','Incluir en patrimonio líquido','Observaciones']
rows=[[1,'Carlos','Rappi','RappiCard','Tarjeta de crédito','Pasivo',0,'','COP',0,''],[1,'Carlos','Rappi','RappiCard','Cuenta de ahorros','Activo',0,'','COP',1,''],[1,'Carlos','PayPal','PayPal','Billetera','Activo',0,'','USD',1,''],[1,'Natalia','PayPal','PayPal','Billetera','Activo',0,'','USD',1,'']]
replace('cuentas',pd.DataFrame(columns=['propietario','entidad','nombre','tipo','saldo_inicial','fecha_saldo','moneda','incluir_patrimonio','estado']))
import_form({'Cuentas':pd.DataFrame(rows,columns=columns)})
d=read('cuentas');assert len(d)==4,d;assert d.nombre.eq('RappiCard').sum()==2;assert d.nombre.eq('PayPal').sum()==2
with connect() as c:sql=c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='cuentas'").fetchone()[0]
assert 'nombre TEXT UNIQUE' not in sql
print('[OK] Importación admite productos homónimos por propietario y tipo.')
