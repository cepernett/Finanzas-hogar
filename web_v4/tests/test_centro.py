import os,tempfile,unittest,sqlite3
from pathlib import Path
from backend import servidor_local as server
from backend import demo,centro
class CentroTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();server.DB=demo.create(Path(self.temp.name)/'demo_temporal.db');os.environ['FHL_V4_DEMO']='1'
 def tearDown(self):self.temp.cleanup();os.environ.pop('FHL_V4_DEMO',None)
 def test_whatsapp_seis_tipos(self):
  for tag in ['#GASTO','#INGRESO','#TRANSFERENCIA','#REEMBOLSO','#INGRESO_ESPERADO','#GASTO_ESPERADO']:
   result=centro.parse_whatsapp(tag+' 2026-12-15 | Cuenta | 20000 | Prueba')
   self.assertEqual(len(result['interpretados']),1)
   self.assertEqual(result['consolidados'],0)
 def test_prompt_catalogos(self):
  result=centro.prompt();self.assertIn('Cuenta corriente',result);self.assertIn('#TRANSFERENCIA',result)
 def test_perfiles(self):
  centro.save_profile({'nombre':'Banco ficticio','entidad':'Banco','patron':'ESTADO DE CUENTA','ejemplo':'ESTADO DE CUENTA\nTotal 100'})
  self.assertEqual(centro.match_profile('ESTADO DE CUENTA','prueba.pdf'),'Banco ficticio')
  self.assertIn('Total 100',centro.profiles()[0]['ejemplo'])
 def test_documento_texto(self):
  result=centro.extract_document(b'Movimiento de prueba','prueba.txt')
  self.assertEqual(result['estado'],'pendiente_revision')
 def test_pdf_contrasena(self):
  try:import fitz
  except ImportError:self.skipTest('PyMuPDF no instalado')
  doc=fitz.open();doc.new_page().insert_text((70,70),'DOCUMENTO PRUEBA');data=doc.tobytes(encryption=fitz.PDF_ENCRYPT_AES_256,owner_pw='owner-test',user_pw='clave-test');doc.close()
  self.assertEqual(centro.extract_document(data,'prueba.pdf')['estado'],'requiere_contrasena')
  self.assertEqual(centro.extract_document(data,'prueba.pdf','incorrecta')['estado'],'contrasena_incorrecta')
  self.assertEqual(centro.extract_document(data,'prueba.pdf','clave-test')['estado'],'pendiente_revision')
if __name__=='__main__':unittest.main()
