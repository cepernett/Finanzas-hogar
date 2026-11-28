import sys,tempfile
from pathlib import Path
import pandas as pd
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
import config.app_config as cfg
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
 cfg.DB=Path(folder)/'same.db'
 import services.database as db;db.DB=cfg.DB
 import services.reconciliation_service as rs
 db.init()
 db.append('cuentas',pd.DataFrame([{'propietario':'Carlos','entidad':'Banco','nombre':'Ahorros','tipo':'Cuenta','saldo_inicial':1000,'fecha_saldo':'2026-10-12','moneda':'COP','incluir_patrimonio':1,'estado':'activo'}]))
 point=rs.save_checkpoints([{'producto_tipo':'cuenta','propietario':'Carlos','entidad':'Banco','producto':'Ahorros','moneda':'COP','naturaleza':'activo','fecha':'2026-10-12','hora':'12:00','tipo_corte':'hora_desconocida','saldo_informado':1000}]).iloc[0]
 db.append('movimientos',pd.DataFrame([{'id':'SAME','documento_id':'W','hash_registro':'hs','fecha_original':'12/10/2026','fecha_normalizada':'2026-10-12','descripcion':'Compra posterior','cuenta':'Ahorros','cuenta_destino':'','propietario':'Carlos','entidad':'Banco','valor':-100,'saldo':0,'tipo':'gasto','categoria':'Otros','subcategoria':'Otros','estado':'confirmado','observaciones':'','origen':'WhatsApp'}]))
 e=rs.same_day_pending();e.loc[:,'relacion_corte']='posterior_al_saldo';e.loc[:,'orden_dia']=2;rs.save_event_order(e)
 expected,_,_=rs.expected_balance(point.producto_clave,'Ahorros','activo','2026-10-13','cierre');assert expected==900,expected
 e.loc[:,'relacion_corte']='incluido_en_saldo';rs.save_event_order(e)
 expected,_,_=rs.expected_balance(point.producto_clave,'Ahorros','activo','2026-10-13','cierre');assert expected==1000,expected
print('[OK] El usuario decide si un movimiento del mismo día está incluido o es posterior al saldo.')
