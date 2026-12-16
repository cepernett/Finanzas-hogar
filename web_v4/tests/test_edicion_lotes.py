import os,sqlite3,tempfile,unittest
from pathlib import Path
from backend import servidor_local as server
from backend.demo import create
class EdicionLotes(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();server.DB=create(Path(self.temp.name)/'demo_temporal.db');os.environ['FHL_V4_DEMO']='1'
 def tearDown(self):self.temp.cleanup();os.environ.pop('FHL_V4_DEMO',None)
 def test_dos_campos_mismo_registro(self):
  row=server.rows('presupuestos')[0]
  x=server.edit_batch('presupuestos',[{'id':row['id'],'changes':{'rubro':'Arriendo actualizado','presupuesto_mensual':2400000},'previous':{'rubro':row['rubro'],'presupuesto_mensual':row['presupuesto_mensual']}}])
  self.assertEqual(x['guardados'],1)
  self.assertEqual(server.rows('presupuestos')[0]['rubro'],'Arriendo actualizado')
 def test_rollback_lote(self):
  rows=server.rows('presupuestos');first=rows[0]
  with self.assertRaises(ValueError):server.edit_batch('presupuestos',[{'id':first['id'],'changes':{'rubro':'CAMBIO'},'previous':{'rubro':first['rubro']}},{'id':9999,'changes':{'rubro':'OTRO'},'previous':{'rubro':'Original'}}])
  self.assertEqual(server.rows('presupuestos')[0]['rubro'],first['rubro'])
 def test_rechazo_campos_derivados(self):
  row=server.rows('presupuestos')[0]
  with self.assertRaises(ValueError):server.edit_batch('presupuestos',[{'id':row['id'],'changes':{'id':100},'previous':{'id':row['id']}}])
 def test_concurrencia(self):
  row=server.rows('presupuestos')[0]
  with self.assertRaises(ValueError):server.edit_batch('presupuestos',[{'id':row['id'],'changes':{'rubro':'Cambio'},'previous':{'rubro':'valor obsoleto'}}])
 def test_produccion_bloqueada(self):
  os.environ.pop('FHL_V4_DEMO')
  with self.assertRaises(PermissionError):server.edit_batch('presupuestos',[{'id':1,'changes':{'rubro':'X'},'previous':{'rubro':'Arriendo'}}])
if __name__=='__main__':unittest.main()
