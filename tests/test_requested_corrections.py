import sys
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from services.income_classification_service import suggest_income
analysis=(B/'modules'/'analisis_financiero.py').read_text(encoding='utf-8')
loader=(B/'modules'/'cargar_documentos.py').read_text(encoding='utf-8')
exporter=(B/'modules'/'exportar.py').read_text(encoding='utf-8')
assert analysis.count('st.data_editor')>=1 and "editable_table('cuentas'" in analysis and "editable_table('presupuestos'" in analysis
for token in ['Escribir otra','Entidad u origen manual','Cuenta destino manual','suggest_income']:
    assert token in loader,token
assert suggest_income('PAGO NOMINA SEPTIEMBRE')[1]=='Salario'
assert suggest_income('BONO POR RESULTADOS')[1]=='Bonos'
for token in ['generate_export','template.exists()','example.exists()','Generar Excel actualizado']:
    assert token in exporter,token
print('[OK] Edición analítica, carga flexible, clasificación de ingresos y exportación dinámica.')
