"""HU-013: conservative, fail-closed updater. Run from repository root."""
from pathlib import Path
import os
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
BRANCH = 'feature/HU-013-aislamiento-pruebas'
FILES = ['APLICAR_HU013_Y_GIT.bat', 'aplicar_hu013.py', 'config/app_config.py', 'INSTALAR_Y_ABRIR.bat', 'EJECUTAR_PRUEBAS_FHL.bat',
         'runner_hu013.py', 'tests/test_hu013_isolation.py', 'docs/README_HU013.md',
         'docs/Finanzas_Hogar_Registro_Acumulativo_HU_v2.5_HU013.docx']


def git(*args):
    p = subprocess.run(['git', *args], cwd=ROOT, text=True, capture_output=True)
    if p.returncode:
        raise RuntimeError(f'git {" ".join(args)}: {p.stderr.strip()}')
    return p.stdout.strip()


def main():
    if not (ROOT / '.git').exists() or not (ROOT / 'config/app_config.py').exists():
        raise RuntimeError('Extraiga el contenido del ZIP en la RAIZ del repositorio clonado (junto a .git y app.py).')
    changes = git('status', '--porcelain', '--untracked-files=all').splitlines()
    tracked = [line for line in changes if not line.startswith('?? ') and line[3:] != 'EJECUTAR_PRUEBAS_FHL.bat']
    if tracked:
        raise RuntimeError('Hay cambios versionados pendientes. No se sobreescriben: ' + '; '.join(tracked[:5]))
    # Untracked data/backups and the preserved stash are intentionally left untouched.
    if git('branch', '--show-current') != BRANCH:
        raise RuntimeError('Debe ejecutarse en la rama HU-013 que ya fue creada.')
    remote = git('remote', 'get-url', 'origin').lower().removesuffix('.git').rstrip('/')
    if not (remote.endswith('github.com/cepernett/finanzas-hogar')):
        raise RuntimeError('El remoto origin no corresponde a cepernett/Finanzas-hogar.')
    git('fetch', 'origin', 'main')
    if git('rev-parse', 'HEAD') != git('rev-parse', 'origin/main'):
        raise RuntimeError('La rama HU-013 no parte de origin/main. No se aplica.')
    cfg = ROOT / 'config/app_config.py'
    original = cfg.read_text(encoding='utf-8')
    expected = "DB=BASE/'database'/'finanzas.db'"
    if original.count(expected) != 1:
        raise RuntimeError('La configuracion difiere del TXT auditado. No se aplican cambios.')
    header = '''import os as _fhl_os
import tempfile as _fhl_tempfile

def _fhl_database_path(base):
    production = (base / 'database' / 'finanzas.db').resolve()
    if _fhl_os.environ.get('FHL_TEST_MODE') != '1':
        return production
    raw = _fhl_os.environ.get('FHL_DB_PATH')
    sandbox = _fhl_os.environ.get('FHL_TEST_ROOT')
    if not raw or not sandbox:
        raise RuntimeError('HU-013: falta ruta temporal obligatoria para pruebas.')
    root = Path(sandbox).resolve()
    candidate = Path(raw).resolve()
    system_temp = Path(_fhl_tempfile.gettempdir()).resolve()
    if root == system_temp or system_temp not in root.parents:
        raise RuntimeError('HU-013: directorio de pruebas no es un subdirectorio temporal dedicado.')
    if root not in candidate.parents or candidate == production or base.resolve() in candidate.parents:
        raise RuntimeError('HU-013: acceso a base real o ruta fuera del aislamiento.')
    return candidate

'''
    updated = original.replace('from pathlib import Path\n', 'from pathlib import Path\n' + header, 1)
    updated = updated.replace(expected, 'DB=_fhl_database_path(BASE)', 1)
    installer = ROOT / 'INSTALAR_Y_ABRIR.bat'
    old_installer = installer.read_text(encoding='utf-8-sig')
    # Replace ONLY the consecutive direct-test commands, leave environment setup and app launch untouched.
    pattern = r'(?m)^(?:"!ENV_PY!" tests\\test_[^\r\n]+\r?\n){2,}'
    matches = list(re.finditer(pattern, old_installer))
    if len(matches) != 1:
        raise RuntimeError('El bloque de pruebas del instalador no coincide. No se modifica.')
    new_installer = re.sub(pattern, 'call EJECUTAR_PRUEBAS_FHL.bat || (pause & exit /b 1)\n', old_installer, count=1)
    # Ensure the runner itself uses the Python selected by the incremental installer.
    new_installer = new_installer.replace('call EJECUTAR_PRUEBAS_FHL.bat ||', 'set "FHL_PYTHON=!ENV_PY!"\ncall EJECUTAR_PRUEBAS_FHL.bat ||', 1)
    runner_bat = ROOT / 'EJECUTAR_PRUEBAS_FHL.bat'
    new_bat = runner_bat.read_text(encoding='utf-8')
    new_bat = new_bat.replace('set "ENV_PY="', 'set "ENV_PY=%FHL_PYTHON%"', 1)
    # A preflight validates all content before any file is changed.
    compile(updated, str(cfg), 'exec')
    compile((ROOT / 'runner_hu013.py').read_text(encoding='utf-8'), 'runner_hu013.py', 'exec')
    compile((ROOT / 'tests/test_hu013_isolation.py').read_text(encoding='utf-8'), 'test_hu013_isolation.py', 'exec')
    try:
        cfg.write_text(updated, encoding='utf-8')
        installer.write_text(new_installer, encoding='utf-8')
        runner_bat.write_text(new_bat, encoding='utf-8')
        # Use the existing Python runtime, not the updater's Python.
        pointer = ROOT / '.runtime_env_path.txt'
        python = pointer.read_text(encoding='utf-8').strip() if pointer.exists() else ''
        if not python or not Path(python).exists():
            python = str(Path(os.environ.get('LOCALAPPDATA', '')) / 'FinanzasFamiliares' / 'venv' / 'Scripts' / 'python.exe')
        if not Path(python).exists():
            raise RuntimeError('No se encontro el Python existente para ejecutar las pruebas.')
        p = subprocess.run([python, str(ROOT / 'runner_hu013.py')], cwd=ROOT)
        if p.returncode:
            raise RuntimeError('Pruebas fallidas: NO se crea commit ni se publica la rama.')
        git('add', '--', *FILES)
        git('commit', '-m', 'HU-013: aislar pruebas SQLite y proteger datos reales')
        git('push', '-u', 'origin', BRANCH)
        print('[OK] HU-013 aplicada, verificada y publicada en rama independiente.')
        print('La rama main NO fue modificada. Revise la rama antes de fusionarla.')
    except Exception:
        print('[AVISO] Rama HU-013 conservada para diagnostico. No se ejecuta reset ni se borran datos.')
        raise


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('[ERROR]', exc)
        sys.exit(1)
