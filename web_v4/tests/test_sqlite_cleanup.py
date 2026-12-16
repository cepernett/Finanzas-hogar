from contextlib import closing
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from backend import demo, servidor_local as server, centro

class SQLiteCleanup(unittest.TestCase):
    def test_archivo_temporal_se_puede_eliminar(self):
        original=server.DB
        old=os.environ.get('FHL_V4_DEMO')
        try:
            with tempfile.TemporaryDirectory() as folder:
                db=demo.create(Path(folder)/'demo_temporal.db')
                server.DB=db
                os.environ['FHL_V4_DEMO']='1'
                self.assertGreater(len(server.rows('cuentas')),0)
                self.assertIn('cuentas',centro.prompt().lower())
                centro.save_profile({'nombre':'Demo','patron':'ESTADO','ejemplo':'ESTADO DE CUENTA'})
                row=server.rows('presupuestos')[0]
                server.edit_batch('presupuestos',[{'id':row['id'],'changes':{'rubro':'Nuevo'},'previous':{'rubro':row['rubro']}}])
                with closing(sqlite3.connect(db)) as con:
                    self.assertEqual(con.execute('PRAGMA integrity_check').fetchone()[0],'ok')
            self.assertFalse(db.exists(),'SQLite temporal debe poder cerrarse y eliminarse')
        finally:
            server.DB=original
            if old is None:os.environ.pop('FHL_V4_DEMO',None)
            else:os.environ['FHL_V4_DEMO']=old
