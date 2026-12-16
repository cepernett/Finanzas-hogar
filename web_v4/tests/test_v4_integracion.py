import unittest,sqlite3,tempfile,os
from pathlib import Path
from backend import demo,servidor_local as s,centro
class V4Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();s.DB=demo.create(Path(self.tmp.name)/'demo_temporal.db');os.environ['FHL_V4_DEMO']='1'
 def tearDown(self):self.tmp.cleanup();os.environ.pop('FHL_V4_DEMO',None)
 def test_budget_owners(self):
  self.assertEqual(len(s.rows('presupuestos')),7)
  self.assertTrue(all(r['propietario'] for r in s.rows('presupuestos')))
 def test_expected_and_recurring(self):
  self.assertGreaterEqual(len(s.rows('eventos_flujo')),4)
  self.assertGreaterEqual(len(s.rows('reglas_flujo')),4)
 def test_cheapest_price(self):
  rice=[r for r in s.rows('precios') if r['producto_normalizado']=='Arroz']
  self.assertEqual(min(rice,key=lambda r:r['precio_comparable'])['comercio'],'Tienda B')
 def test_edit_atomic(self):
  r=s.rows('presupuestos')[0]
  x=s.edit_batch('presupuestos',[{'id':r['id'],'changes':{'rubro':'Nuevo','propietario':'Persona B'},'previous':{'rubro':r['rubro'],'propietario':r['propietario']}}])
  self.assertEqual(x['guardados'],1)
  self.assertEqual(s.rows('presupuestos')[0]['propietario'],'Persona B')
 def test_no_production_write(self):
  os.environ.pop('FHL_V4_DEMO')
  with self.assertRaises(PermissionError):s.edit_batch('presupuestos',[])
 def test_whatsapp_status(self):
  result=centro.parse_whatsapp('#SALDO 2026-12-15 | Cuenta corriente | 100000')
  self.assertEqual(result['consolidados'],0)
  self.assertEqual(len(result['interpretados']),1)
 def test_prompt(self):
  p=centro.prompt();self.assertIn('#SALDO',p);self.assertIn('#TRANSFERENCIA',p)
 def test_pdf_password(self):
  try:import fitz
  except ImportError:self.skipTest('PyMuPDF no disponible')
  doc=fitz.open();doc.new_page().insert_text((50,50),'Prueba')
  data=doc.tobytes(encryption=fitz.PDF_ENCRYPT_AES_256,user_pw='demo',owner_pw='owner');doc.close()
  self.assertEqual(centro.extract_document(data,'test.pdf')['estado'],'requiere_contrasena')
  self.assertEqual(centro.extract_document(data,'test.pdf','mala')['estado'],'contrasena_incorrecta')
  result=centro.extract_document(data,'test.pdf','demo');self.assertEqual(result['estado'],'pendiente_revision');self.assertTrue(result.get('preview_b64'))
if __name__=='__main__':unittest.main()
