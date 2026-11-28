import gc,sqlite3,sys,tempfile
from contextlib import closing
from pathlib import Path
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from services.reset_service import reset_data,restore_backup
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
 db=Path(folder)/'test.db';backups=Path(folder)/'backups'
 with closing(sqlite3.connect(db)) as c:
  c.execute('CREATE TABLE movimientos(id TEXT PRIMARY KEY, valor REAL)')
  c.execute('CREATE TABLE cuentas(id INTEGER PRIMARY KEY, nombre TEXT)')
  c.execute("INSERT INTO movimientos VALUES('m1',100)")
  c.execute("INSERT INTO cuentas VALUES(1,'Cuenta')")
  c.commit()
 result=reset_data(['movimientos'],db,backups)
 assert Path(result['backup']).exists()
 with closing(sqlite3.connect(db)) as c:
  assert c.execute('SELECT COUNT(*) FROM movimientos').fetchone()[0]==0
  assert c.execute('SELECT COUNT(*) FROM cuentas').fetchone()[0]==1
 restore_backup(result['backup'],db)
 with closing(sqlite3.connect(db)) as c:
  assert c.execute('SELECT COUNT(*) FROM movimientos').fetchone()[0]==1
  assert c.execute('SELECT COUNT(*) FROM cuentas').fetchone()[0]==1
 gc.collect()
print('[OK] Reinicio selectivo crea copia, conserva tablas no elegidas y permite restaurar sin bloquear archivos temporales en Windows.')
