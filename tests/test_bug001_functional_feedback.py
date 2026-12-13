import sys
from decimal import Decimal
from pathlib import Path
import pandas as pd
B=Path(__file__).resolve().parents[1];sys.path.insert(0,str(B))
from config.app_config import MODULES
from modules.analisis_financiero import account_balances_for_chart
assert 'Comparar versiones' not in MODULES
assert 'comparar_versiones' not in (B/'app.py').read_text(encoding='utf-8')
assert '--server.headless true' in (B/'INICIAR_APLICACION.bat').read_text(encoding='utf-8')
data=pd.DataFrame({'nombre':['Cuenta A','Cuenta B'],'saldo_inicial':[Decimal('100.10'),'200.20'],'saldo_calculado':[150,250.25]})
chart=account_balances_for_chart(data)
assert list(chart.columns)==['nombre','tipo_saldo','valor'] and len(chart)==4
assert chart['valor'].dtype=='float64' and abs(chart['valor'].sum()-700.55)<0.000001
print('[OK] BUG-001 analisis financiero, modulo eliminado y apertura unica.')
