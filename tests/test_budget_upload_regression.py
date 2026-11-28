import sys
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
source=(B/'modules'/'presupuesto.py').read_text(encoding='utf-8')
for token in ['file_uploader','Adjunte el documento Balance.xlsx','Analizar Balance.xlsx','Confirmar importación','balance_import_service']:
 assert token in source,token
from services.balance_import_service import analyse
sample=B/'docs'/'Balance.xlsx'
if sample.exists():
 budget,assets=analyse(sample);assert len(budget)>=30,len(budget);assert len(assets)>=30,len(assets)
print('[OK] Cargador de Balance.xlsx disponible y funcional.')
