import unittest
from backend.recurrentes import suggestions
class Recurrentes(unittest.TestCase):
 def test_superior_5(self):
  x=suggestions([{'concepto':'Internet','valor_esperado':100000}],[{'concepto':'Internet','valor_proyectado':108000}])
  self.assertEqual(len(x),1);self.assertEqual(x[0]['desviacion_pct'],'8.00');self.assertEqual(x[0]['estado'],'sugerencia_pendiente_aprobacion')
 def test_igual_5_no_sugiere(self):
  self.assertEqual(suggestions([{'concepto':'Internet','valor_esperado':100000}],[{'concepto':'Internet','valor_proyectado':105000}]),[])
if __name__=='__main__':unittest.main()
