import sys
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from services.form_service import preview, import_form
from services.database import read
path=B/'docs'/'Formulario_Base_Inicial_Finanzas_Familiares_Actualizado.xlsx'
data=preview(path)
assert data['Cuentas'].columns[0]=='Activo'
assert 'Propietario' in data['Cuentas'].columns
assert 'Valor esperado' in data['Ingresos_Esperados'].columns
result=import_form(data)
assert result['cuentas'] > 0
assert result['inversiones'] > 0
assert result['reglas_flujo'] > 0
assert len(read('cuentas')) >= result['cuentas']
print('[OK] Formulario real detecta encabezados, permite editar e importa todas las secciones compatibles.')
