import sys
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from config.app_config import MODULES
from services.form_service import preview
from services.cashflow_service import project
required=['Configuración inicial','Flujo de caja y previsión','Comparador de precios','Comparar versiones']
assert all(x in MODULES for x in required)
assert 'Inversiones' in preview(B/'docs'/'Formulario_Base_Inicial_Finanzas_Familiares_Actualizado.xlsx')
checks={'modules/registrar_whatsapp.py':['Prompt factura','Compras detalladas','parse_purchase'],'modules/presupuesto.py':['Presupuesto autoconstruido','Real vs. esperado','Balance.xlsx'],'modules/configuracion_inicial.py':['Consultar en Internet','TRM manual'],'modules/analisis_financiero.py':['plotly_chart','Saldos y patrimonio','Compras y productos','Inversiones']}
for rel,tokens in checks.items():
 s=(B/rel).read_text(encoding='utf-8')
 for token in tokens:assert token in s,(rel,token)
for rel in ['services/document_service.py','services/ocr_service.py','services/profile_service.py','services/purchase_service.py','services/whatsapp_service.py','services/balance_import_service.py']:
 assert (B/rel).exists(),rel
assert len(project())==6
print('[OK] Evolución completa sin eliminación de servicios funcionales.')
