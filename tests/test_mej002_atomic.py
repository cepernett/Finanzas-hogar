from pathlib import Path
from tempfile import TemporaryDirectory
import sqlite3,os,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from services.persistencia_whatsapp_segura import save_validated,COLUMNS
row={'tipo':'gasto','fecha_normalizada':'2026-12-12','fecha_original':'12/12/2026','descripcion':'Mercado','cuenta':'Cuenta A','valor':-100,'categoria':'Alimentos','subcategoria':'Mercado','propietario':'Carlos'}
with TemporaryDirectory(prefix='FHL_TEST_ATOMIC_') as t:
 os.environ['FHL_TEST_MODE']='1';os.environ['FHL_TEST_ROOT']=t
 db=Path(t)/'test.db';c=sqlite3.connect(db)
 c.execute('CREATE TABLE movimientos ('+', '.join(f'{x} TEXT' for x in COLUMNS)+')')
 c.commit();c.close()
 assert save_validated(db,[row,row])=={'guardados':1,'duplicados':1}
 assert save_validated(db,[row])=={'guardados':0,'duplicados':1}
 try:save_validated(db,[row,{**row,'tipo':'transferencia'}]);assert False
 except ValueError:pass
 c=sqlite3.connect(db);assert c.execute('SELECT count(*) FROM movimientos').fetchone()[0]==1;c.close()
 del os.environ['FHL_TEST_MODE']
 try:save_validated(db,[row]);assert False
 except PermissionError:pass
print('[OK] MEJ-002 persistencia: transaccion, deduplicacion y bloqueo de produccion')
