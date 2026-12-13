from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3,sys
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from services.hu014_validation import validate_movement,persist_movements
base={'fecha_normalizada':'2026-12-12','descripcion':'Pago servicio','cuenta':'Cuenta A','valor':-100,'tipo':'gasto','categoria':'Hogar','subcategoria':'Servicios','origen':'WhatsApp'}
assert not validate_movement(base,{'Cuenta A'})
assert validate_movement({**base,'tipo':'transferencia','cuenta_destino':'Externa'},{'Cuenta A'})
assert validate_movement({**base,'valor':float('nan')},{'Cuenta A'})
with TemporaryDirectory() as tmp:
 path=Path(tmp)/'test.db';c=sqlite3.connect(path)
 c.execute('CREATE TABLE cuentas(nombre TEXT)');c.execute("INSERT INTO cuentas VALUES ('Cuenta A')")
 c.execute('CREATE TABLE movimientos(id TEXT PRIMARY KEY,documento_id TEXT,hash_registro TEXT UNIQUE,fecha_original TEXT,fecha_normalizada TEXT,descripcion TEXT,cuenta TEXT,cuenta_destino TEXT,propietario TEXT,entidad TEXT,valor REAL,saldo REAL,tipo TEXT,categoria TEXT,subcategoria TEXT,estado TEXT,observaciones TEXT,origen TEXT)')
 c.commit();c.close()
 a=persist_movements(path,[base]);b=persist_movements(path,[base])
 assert a['guardados']==1 and b['duplicados']==1,(a,b)
 c=sqlite3.connect(path);assert c.execute('SELECT estado FROM movimientos').fetchone()[0]=='confirmado';c.close()
print('[OK] HU-014: validacion y persistencia atomica en base temporal')
