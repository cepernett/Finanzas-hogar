import sqlite3,pandas as pd
from contextlib import contextmanager
from config.app_config import DB
SCHEMA="""CREATE TABLE IF NOT EXISTS cuentas(id INTEGER PRIMARY KEY AUTOINCREMENT,propietario TEXT,entidad TEXT,nombre TEXT UNIQUE,tipo TEXT,saldo_inicial REAL,fecha_saldo TEXT,moneda TEXT,incluir_patrimonio INT,estado TEXT);CREATE TABLE IF NOT EXISTS activos_apertura(id INTEGER PRIMARY KEY AUTOINCREMENT,nombre TEXT,categoria TEXT,valor REAL,destino TEXT,entidad TEXT,propietario TEXT);CREATE TABLE IF NOT EXISTS pasivos_apertura(id INTEGER PRIMARY KEY AUTOINCREMENT,nombre TEXT,categoria TEXT,valor REAL);CREATE TABLE IF NOT EXISTS presupuestos(id INTEGER PRIMARY KEY AUTOINCREMENT,tipo TEXT,grupo TEXT,rubro TEXT,esencialidad TEXT,frecuencia TEXT,monto REAL,presupuesto_mensual REAL,presupuesto_anual REAL,categoria TEXT,subcategoria TEXT,vigencia TEXT);CREATE TABLE IF NOT EXISTS cuentas(id INTEGER PRIMARY KEY AUTOINCREMENT,propietario TEXT,entidad TEXT,nombre TEXT UNIQUE,tipo TEXT,saldo_inicial REAL,fecha_saldo TEXT,moneda TEXT,incluir_patrimonio INT,estado TEXT);CREATE TABLE IF NOT EXISTS activos_apertura(id INTEGER PRIMARY KEY AUTOINCREMENT,nombre TEXT,categoria TEXT,valor REAL,destino TEXT,entidad TEXT,propietario TEXT);CREATE TABLE IF NOT EXISTS pasivos_apertura(id INTEGER PRIMARY KEY AUTOINCREMENT,nombre TEXT,categoria TEXT,valor REAL);CREATE TABLE IF NOT EXISTS presupuestos(id INTEGER PRIMARY KEY AUTOINCREMENT,tipo TEXT,grupo TEXT,rubro TEXT,esencialidad TEXT,frecuencia TEXT,monto REAL,presupuesto_mensual REAL,presupuesto_anual REAL,categoria TEXT,subcategoria TEXT,vigencia TEXT);CREATE TABLE IF NOT EXISTS documentos(id TEXT PRIMARY KEY,hash TEXT UNIQUE,nombre TEXT,tipo TEXT,perfil TEXT,propietario TEXT,entidad TEXT,fecha_documento TEXT,fecha_carga TEXT,filas INT,estado TEXT);CREATE TABLE IF NOT EXISTS movimientos(id TEXT PRIMARY KEY,documento_id TEXT,hash_registro TEXT UNIQUE,fecha_original TEXT,fecha_normalizada TEXT,descripcion TEXT,cuenta TEXT,cuenta_destino TEXT,propietario TEXT,entidad TEXT,valor REAL,saldo REAL,tipo TEXT,categoria TEXT,subcategoria TEXT,estado TEXT,observaciones TEXT,origen TEXT);CREATE TABLE IF NOT EXISTS compras(id TEXT PRIMARY KEY,fecha TEXT,comercio TEXT,numero_factura TEXT,persona TEXT,categoria TEXT,subcategoria TEXT,total_factura REAL,total_items REAL,diferencia REAL,estado TEXT,observaciones TEXT);CREATE TABLE IF NOT EXISTS compra_items(id TEXT PRIMARY KEY,compra_id TEXT,seleccionar INT,categoria TEXT,subcategoria TEXT,producto_original TEXT,producto_normalizado TEXT,marca TEXT,presentacion TEXT,cantidad REAL,unidad TEXT,precio_unitario REAL,descuento REAL,impuesto REAL,total_linea REAL,incluir INT);CREATE TABLE IF NOT EXISTS pagos_compra(id TEXT PRIMARY KEY,compra_id TEXT,cuenta TEXT,valor REAL,movimiento_id TEXT,estado TEXT);CREATE TABLE IF NOT EXISTS inversiones(id TEXT PRIMARY KEY,fecha_normalizada TEXT,propietario TEXT,entidad TEXT,portafolio TEXT,saldo_anterior REAL,aportes REAL,retiros REAL,rendimiento REAL,comisiones REAL,saldo_nuevo REAL,estado TEXT);CREATE TABLE IF NOT EXISTS historial(id INTEGER PRIMARY KEY AUTOINCREMENT,tabla TEXT,registro_id TEXT,campo TEXT,anterior TEXT,nuevo TEXT,fecha TEXT,motivo TEXT);CREATE TABLE IF NOT EXISTS catalogos(tipo TEXT,valor TEXT,UNIQUE(tipo,valor));"""
def connect():
 DB.parent.mkdir(parents=True,exist_ok=True);return sqlite3.connect(DB)

@contextmanager
def managed_connection():
 c=connect()
 try:
  yield c
  c.commit()
 except Exception:
  c.rollback()
  raise
 finally:
  c.close()

def _migrate_cuentas_unique(c):
 row=c.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='cuentas'").fetchone()
 if not row or 'nombre TEXT UNIQUE' not in (row[0] or ''):return False
 c.execute('ALTER TABLE cuentas RENAME TO cuentas_legacy_unique')
 c.execute('CREATE TABLE cuentas(id INTEGER PRIMARY KEY AUTOINCREMENT,propietario TEXT,entidad TEXT,nombre TEXT,tipo TEXT,saldo_inicial REAL,fecha_saldo TEXT,moneda TEXT,incluir_patrimonio INT,estado TEXT)')
 c.execute('INSERT INTO cuentas(id,propietario,entidad,nombre,tipo,saldo_inicial,fecha_saldo,moneda,incluir_patrimonio,estado) SELECT id,propietario,entidad,nombre,tipo,saldo_inicial,fecha_saldo,moneda,incluir_patrimonio,estado FROM cuentas_legacy_unique')
 c.execute('DROP TABLE cuentas_legacy_unique')
 return True

def init():
 with managed_connection() as c:
  c.executescript(SCHEMA)
  c.executescript(EXTENDED_SCHEMA)
  _migrate_cuentas_unique(c)

def read(t):
 init()
 with managed_connection() as c:return pd.read_sql_query(f'SELECT * FROM {t}',c)
def append(t,df,ignore=True):
 if df is None or df.empty:return 0
 init()
 with managed_connection() as c:
  cols=list(df.columns);b=c.total_changes;verb='INSERT OR IGNORE' if ignore else 'INSERT';c.executemany(f"{verb} INTO {t} ({','.join(cols)}) VALUES ({','.join(['?']*len(cols))})",[tuple(None if pd.isna(v) else v for v in r) for r in df.itertuples(index=False,name=None)]);return c.total_changes-b
def replace(t,df):
 init()
 with managed_connection() as c:
  c.execute(f'DELETE FROM {t}')
  if df is not None and not df.empty:df.to_sql(t,c,if_exists='append',index=False)
def bulk(ids,changes):
 init()
 with managed_connection() as c:
  for rid in ids:
   for k,v in changes.items():c.execute(f'UPDATE movimientos SET {k}=? WHERE id=?',(v,rid))
def catalogs(kind):
 d=read('catalogos');return sorted(d[d.tipo==kind].valor.unique()) if not d.empty else []
def execute(sql,args=()):
 init()
 with managed_connection() as c:return c.execute(sql,args).rowcount
def options(table,column):
 d=read(table);return sorted(d[column].dropna().astype(str).unique()) if not d.empty else []

EXTENDED_SCHEMA='''
CREATE TABLE IF NOT EXISTS reglas_flujo(id INTEGER PRIMARY KEY AUTOINCREMENT,activo INTEGER,naturaleza TEXT,persona TEXT,concepto TEXT,categoria TEXT,subcategoria TEXT,entidad TEXT,cuenta_origen TEXT,cuenta_destino TEXT,valor_esperado REAL,frecuencia TEXT,intervalo INTEGER,quincena TEXT,dia INTEGER,fecha_inicio TEXT,fecha_fin TEXT,metodo TEXT,esencialidad TEXT,prioridad TEXT,permite_aplazar TEXT,observaciones TEXT);
CREATE TABLE IF NOT EXISTS eventos_flujo(id TEXT PRIMARY KEY,regla_id INTEGER,fecha_proyectada TEXT,periodo TEXT,naturaleza TEXT,concepto TEXT,valor_proyectado REAL,valor_real REAL,movimiento_id TEXT,estado TEXT,cuenta_origen TEXT,cuenta_destino TEXT);
CREATE TABLE IF NOT EXISTS tasas_cambio(id INTEGER PRIMARY KEY AUTOINCREMENT,fecha TEXT,moneda_origen TEXT,moneda_destino TEXT,tasa REAL,fuente TEXT,tipo_tasa TEXT,observaciones TEXT,UNIQUE(fecha,moneda_origen,moneda_destino,fuente));
CREATE TABLE IF NOT EXISTS precios(id INTEGER PRIMARY KEY AUTOINCREMENT,fecha TEXT,producto_original TEXT,producto_normalizado TEXT,familia TEXT,variante TEXT,marca TEXT,presentacion TEXT,cantidad_paquete REAL,unidad_presentacion TEXT,contenido_total REAL,unidad_comparable TEXT,precio_total REAL,precio_comparable REAL,comercio TEXT,promocion TEXT,observaciones TEXT);
'''
def ensure_extended_schema():
 with managed_connection() as c:c.executescript(EXTENDED_SCHEMA)

RECONCILIATION_SCHEMA='''
CREATE TABLE IF NOT EXISTS puntos_saldo(
 id TEXT PRIMARY KEY,producto_tipo TEXT,producto_clave TEXT,propietario TEXT,entidad TEXT,producto TEXT,
 moneda TEXT,fecha TEXT,hora TEXT,tipo_corte TEXT,fuente TEXT,calidad TEXT,saldo_informado REAL,
 saldo_esperado REAL,diferencia REAL,diferencia_porcentual REAL,estado_conciliacion TEXT,
 causa TEXT,observaciones TEXT,fecha_registro TEXT
);
CREATE TABLE IF NOT EXISTS orden_eventos_saldo(
 id INTEGER PRIMARY KEY AUTOINCREMENT,punto_saldo_id TEXT,movimiento_id TEXT,fecha TEXT,
 relacion_corte TEXT,orden_dia INTEGER,observaciones TEXT,
 UNIQUE(punto_saldo_id,movimiento_id)
);
CREATE TABLE IF NOT EXISTS conciliaciones_saldo(
 id TEXT PRIMARY KEY,punto_saldo_id TEXT,producto_clave TEXT,fecha TEXT,diferencia_inicial REAL,
 diferencia_pendiente REAL,estado TEXT,causa TEXT,observaciones TEXT,fecha_resolucion TEXT,movimiento_resolucion_id TEXT
);
'''
_original_init=init
def init():
 _original_init()
 with managed_connection() as c:c.executescript(RECONCILIATION_SCHEMA)
