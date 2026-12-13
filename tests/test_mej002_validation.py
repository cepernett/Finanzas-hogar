from pathlib import Path
import sys
import pandas as pd
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from services.validacion_whatsapp import validate_rows
base={'tipo':'gasto','fecha_normalizada':'2026-12-12','descripcion':'Mercado','cuenta':'Cuenta A','cuenta_destino':'','valor':-100,'categoria':'Alimentos','subcategoria':'Mercado'}
valid,review=validate_rows(pd.DataFrame([base]),{'Cuenta A','Cuenta B'})
assert len(valid)==1 and not review
for bad in [{**base,'valor':0},{**base,'tipo':'transferencia','cuenta_destino':'Externa'},{**base,'tipo':'ingreso_esperado'}]:
 v,r=validate_rows(pd.DataFrame([bad]),{'Cuenta A','Cuenta B'})
 assert not v and len(r)==1,(v,r)
print('[OK] MEJ-002: validaciones de movimientos, transferencias externas y previsiones')
