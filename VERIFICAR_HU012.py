from pathlib import Path
import subprocess, sys

ROOT = Path(__file__).resolve().parent
required = [
    "domain/money.py", "services/multicurrency_service.py",
    "migrations/001_hu012_multicurrency.py",
    "tests/test_hu012_money.py", "tests/test_hu012_migration.py",
]
missing = [p for p in required if not (ROOT / p).exists()]
if missing:
    print("[ERROR] Faltan archivos:", ", ".join(missing))
    raise SystemExit(1)
for test in ["tests/test_hu012_money.py", "tests/test_hu012_migration.py"]:
    print(f"Ejecutando {test}")
    result = subprocess.run([sys.executable, str(ROOT / test)], cwd=ROOT)
    if result.returncode:
        raise SystemExit(result.returncode)
print("[OK] Incremento HU-012 verificado.")
