import gc
import json
import sqlite3
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from backend import servidor_local as server

class TestServidorLocal(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();server.DB=Path(cls.tmp.name)/'test.db'
  with sqlite3.connect(server.DB) as db:
   db.execute('CREATE TABLE cuentas(nombre TEXT,moneda TEXT,saldo_inicial REAL,propietario TEXT)')
   db.executemany('INSERT INTO cuentas VALUES (?,?,?,?)',[('A','COP',100000,'Prueba'),('B','USD',100,'Prueba')])
   db.execute('CREATE TABLE movimientos(id TEXT,tipo TEXT,valor REAL)')
   db.execute("INSERT INTO movimientos VALUES ('1','transferencia',50000)")
  cls.http=ThreadingHTTPServer(('127.0.0.1',0),server.Handler)
  cls.thread=threading.Thread(target=cls.http.serve_forever,daemon=True);cls.thread.start()
  cls.url='http://127.0.0.1:'+str(cls.http.server_port)
 @classmethod
 def tearDownClass(cls):cls.http.shutdown();cls.http.server_close();cls.thread.join(timeout=5);gc.collect();cls.tmp.cleanup()
 def get(self,path):return json.load(urlopen(self.url+path))
 def test_health(self):self.assertEqual(self.get('/api/health')['modo'],'solo lectura')
 def test_separacion_monedas(self):
  x=self.get('/api/resumen')['por_moneda'];self.assertEqual(x['COP']['saldo_inicial'],100000);self.assertEqual(x['USD']['saldo_inicial'],100)
 def test_no_tablas_arbitrarias(self):
  with self.assertRaises(HTTPError) as err:urlopen(self.url+'/api/tabla/secretos')
  self.assertEqual(err.exception.code,404)
 def test_no_escritura(self):
  with self.assertRaises(HTTPError) as err:urlopen(Request(self.url+'/api/tabla/movimientos',data=b'{}',method='POST'))
  self.assertEqual(err.exception.code,405)
 def test_bootstrap(self):
  x=self.get('/api/v4/bootstrap')
  self.assertEqual(len(x['accounts']),2)
  self.assertEqual(len(x['monedas']),2)
  self.assertTrue(all(a[2]==0 for a in x['accounts']))
 def test_demo_edit_requires_flag(self):
  from backend import servidor_local as server
  with self.assertRaises(PermissionError):server.edit_batch('cuentas',[{'id':1,'changes':{'nombre':'Nuevo'},'previous':{'nombre':'A'}}])
 def test_html(self):self.assertIn('Finanzas Familiares V4 | Datos reales',urlopen(self.url).read().decode('utf-8'))
if __name__=='__main__':unittest.main()
