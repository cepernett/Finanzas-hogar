import sys
from pathlib import Path
import pandas as pd

B = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(B))

from components.financial_table import config_for

sample = pd.DataFrame({
    'Fecha saldo': pd.to_datetime(['2026-10-03']),
    'Saldo inicial': [1000.0],
    'Fecha inicio': pd.to_datetime(['2026-10-01']),
    'Valor esperado': [2500.0],
})
config = config_for(sample)
assert config['Fecha saldo']['type_config']['type'] == 'date'
assert config['Fecha inicio']['type_config']['type'] == 'date'
assert config['Saldo inicial']['type_config']['type'] == 'number'
assert config['Valor esperado']['type_config']['type'] == 'number'
print('[OK] Fechas y columnas monetarias usan tipos compatibles en tablas editables.')
