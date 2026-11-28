import sys
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from config.app_config import APP_TITLE,MODULES
from services.database import init
from services.date_service import normalize
from services.purchase_service import parse,recalculate
init();assert APP_TITLE=='Finanzas Familiares';assert len(MODULES)>=14
mods=['analisis_financiero','configuracion_financiera','presupuesto','cargar_documentos','registrar_whatsapp','centro_revision','compras_productos','conciliar_compra_pago','normalizar_productos','movimientos','inversiones','mantenimiento_perfiles','historial','exportar']
for m in mods:
 p=B/'modules'/f'{m}.py';assert p.exists(),m;assert 'def render' in p.read_text(encoding='utf-8'),m
assert normalize('12/07',2026)=='2026-07-12'
assert len(list((B/'profiles').glob('*.json')))==9
for f in ['PROMPT_FACTURA_COMPRA.md','PROMPT_CREAR_PERFIL.md','PROMPT_WHATSAPP_MOVIMIENTOS.md']:assert (B/'docs'/f).exists(),f
text='\n'.join(['#COMPRA TEST-001 | 2026-09-08 | EURO | 100 | Carlos | Mercado | Alimentos | F1','#PRODUCTO TEST-001 | Mercado | Alimentos | Producto | Marca | UND | 1 | UND | 100 | 0 | 19 | 100','#PAGO TEST-001 | Tarjeta | 100'])
p,e=parse(text);assert not e;assert recalculate(p)['difference']==0
for bat in ['INSTALAR_Y_ABRIR.bat','INICIAR_APLICACION.bat','DETENER_APLICACION.bat']:assert (B/bat).exists()
print('[OK] Arquitectura modular, 12 módulos, fechas, perfiles, prompts y paquetes.')

# Contratos entre modulos y servicios
from services.ocr_service import extract as extract_rows
from services.document_service import open_document
from services.profile_service import load
import pymupdf as fitz
pdf=fitz.open();page=pdf.new_page(width=1000,height=1500);page.insert_text((100,1200),'12/07 COMPRA PRUEBA 1000');raw=pdf.tobytes();pdf.close()
doc=open_document(raw,'prueba.pdf')
profile=load('bancolombia.json')
result=extract_rows(doc,0,profile,profile['pages']['0'])
assert isinstance(result,list)
assert all(isinstance(row,dict) for row in result)
# Evitar colisiones entre la funcion visual render y el renderizador documental
assert 'render as render_document' in (B/'modules'/'cargar_documentos.py').read_text(encoding='utf-8')
assert 'render as render_document' in (B/'modules'/'mantenimiento_perfiles.py').read_text(encoding='utf-8')
