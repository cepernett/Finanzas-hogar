"""HU-013: test the path guard without connecting to production."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='FHL_HU013_VERIFY_') as tmp:
    env = os.environ.copy()
    env['FHL_TEST_MODE'] = '1'
    env['FHL_TEST_ROOT'] = tmp
    env['FHL_DB_PATH'] = str(Path(tmp) / 'test.db')
    code = 'from config.app_config import DB; from pathlib import Path; import os; assert Path(DB).resolve() == Path(os.environ["FHL_DB_PATH"]).resolve()'
    p = subprocess.run([sys.executable, '-c', code], cwd=ROOT, env=env)
    assert p.returncode == 0
    env['FHL_DB_PATH'] = str(ROOT / 'database' / 'finanzas.db')
    p = subprocess.run([sys.executable, '-c', 'from config.app_config import DB'], cwd=ROOT, env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    assert p.returncode != 0, 'La ruta de produccion fue aceptada en modo pruebas'
print('[OK] HU-013: ruta temporal admitida y ruta real bloqueada.')
