"""HU-013: run every standalone test in a fresh isolated SQLite environment."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
REAL = ROOT / 'database' / 'finanzas.db'
REPORT = ROOT / 'resultado_pruebas_actual.txt'


def fingerprint():
    result = {}
    for suffix in ('', '-wal', '-shm', '-journal'):
        path = Path(str(REAL) + suffix)
        if path.exists():
            result[suffix or 'db'] = hashlib.sha256(path.read_bytes()).hexdigest()
    return result


def run():
    before = fingerprint()
    tests = sorted((ROOT / 'tests').glob('test_*.py'))
    if not tests:
        print('[ERROR] No se encontraron pruebas.'); return 1
    results = []
    with REPORT.open('w', encoding='utf-8') as report:
        report.write('HU-013 - PRUEBAS AISLADAS\n')
        for test in tests:
            with tempfile.TemporaryDirectory(prefix='FHL_HU013_') as tmp:
                env = os.environ.copy()
                env['FHL_TEST_MODE'] = '1'
                env['FHL_TEST_ROOT'] = tmp
                env['FHL_DB_PATH'] = str(Path(tmp) / 'finanzas_test.db')
                env['PYTHONDONTWRITEBYTECODE'] = '1'
                # No alteramos el entorno Python ni los datos de produccion.
                proc = subprocess.run([sys.executable, str(test)], cwd=str(ROOT),
                                      env=env, text=True, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, errors='replace')
                safe = fingerprint() == before
                ok = proc.returncode == 0 and safe
                results.append(ok)
                state = 'APROBADA' if ok else 'FALLIDA'
                line = f'[{state}] {test.name}'
                print(line, flush=True)
                report.write(f'\n===== {test.name} =====\n{proc.stdout}\n{line}\n')
                if not safe:
                    report.write('ALERTA: cambio detectado en archivos SQLite reales. Ejecucion detenida.\n')
                    print('[ALERTA] Se detecto un cambio en SQLite real. Deteniendo.')
                    break
        total, passed = len(results), sum(results)
        summary = f'Total: {total} | Aprobadas: {passed} | Fallidas: {total-passed}'
        print(summary)
        report.write('\n' + summary + '\n')
    return 0 if len(results) == len(tests) and all(results) and fingerprint() == before else 1


if __name__ == '__main__':
    sys.exit(run())
