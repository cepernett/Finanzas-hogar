import os,sqlite3,sys,tempfile
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
import config.app_config as cfg
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
 cfg.DB=Path(folder)/'test.db'
 import services.database as db;db.DB=cfg.DB
 import services.reconciliation_service as rs
 db.init()
 db.append('cuentas',__import__('pandas').DataFrame([{'propietario':'Carlos','entidad':'Banco','nombre':'Ahorros','tipo':'Cuenta de ahorros','saldo_inicial':514800,'fecha_saldo':'2026-10-12','moneda':'COP','incluir_patrimonio':1,'estado':'activo'}]))
 rs.save_checkpoints([{'producto_tipo':'cuenta','propietario':'Carlos','entidad':'Banco','producto':'Ahorros','moneda':'COP','naturaleza':'activo','fecha':'2026-10-12','hora':'23:59','tipo_corte':'cierre','saldo_informado':514800}])
 db.append('movimientos',__import__('pandas').DataFrame([{'id':'M1','documento_id':'W','hash_registro':'h1','fecha_original':'10/10/2026','fecha_normalizada':'2026-10-10','descripcion':'Histórico','cuenta':'Ahorros','cuenta_destino':'','propietario':'Carlos','entidad':'Banco','valor':-50000,'saldo':0,'tipo':'gasto','categoria':'Otros','subcategoria':'Otros','estado':'confirmado','observaciones':'','origen':'WhatsApp'}]))
 first=rs.checkpoints().iloc[-1];assert first.saldo_informado==514800
 db.append('movimientos',__import__('pandas').DataFrame([{'id':'M2','documento_id':'W','hash_registro':'h2','fecha_original':'13/10/2026','fecha_normalizada':'2026-10-13','descripcion':'Posterior','cuenta':'Ahorros','cuenta_destino':'','propietario':'Carlos','entidad':'Banco','valor':-20000,'saldo':0,'tipo':'gasto','categoria':'Otros','subcategoria':'Otros','estado':'confirmado','observaciones':'','origen':'WhatsApp'}]))
 expected,net,_=rs.expected_balance(first.producto_clave,'Ahorros','activo','2026-10-14');assert expected==494800,(expected,net)
 result=rs.save_checkpoints([{'producto_tipo':'cuenta','propietario':'Carlos','entidad':'Banco','producto':'Ahorros','moneda':'COP','naturaleza':'activo','fecha':'2026-10-14','hora':'23:59','tipo_corte':'cierre','saldo_informado':489800}])
 assert result.iloc[0].diferencia==-5000
 assert len(rs.reconciliation_history())==1
print('[OK] El saldo confirmado ancla el corte, el histórico no se reaplica y la diferencia se conserva.')
