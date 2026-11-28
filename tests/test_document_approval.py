import sys
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from services.number_service import parse_money
cases={
 '$29.900,00':29900.0,
 '$ 1.250.000,50':1250000.5,
 '1,250,000.50':1250000.5,
 '250.000-':-250000.0,
 '-29.900,00':-29900.0,
 '29900':29900.0,
}
for raw,expected in cases.items():assert parse_money(raw)==expected,(raw,parse_money(raw),expected)
source=(B/'modules'/'cargar_documentos.py').read_text(encoding='utf-8')
assert 'parse_money(raw_value)' in source
assert "except:continue" not in source.replace(' ','')
assert 'filas no se guardaron' in source
print('[OK] conversion monetaria y reporte de filas rechazadas')
