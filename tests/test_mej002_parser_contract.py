from pathlib import Path
import sys
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from services.whatsapp_service import parse_simple
from services.validacion_whatsapp import validate_rows
sample='#GASTO 2026-12-10 | CUENTA_PRUEBA | 25000 | Alimentacion | Mercado | Compra de prueba | PERSONA_PRUEBA | Comercio ficticio'
parsed,errors=parse_simple(sample)
assert isinstance(parsed,pd.DataFrame) and isinstance(errors,pd.DataFrame)
assert len(parsed)==1 and errors.empty,(parsed,errors)
valid,review=validate_rows(parsed,{'CUENTA_PRUEBA'})
assert len(valid)==1 and not review,(valid,review)
print('[OK] MEJ-002: parser devuelve dos DataFrames y validador recibe solo movimientos')
