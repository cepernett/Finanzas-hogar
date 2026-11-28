from pathlib import Path
B=Path(__file__).resolve().parents[1]
installer=(B/'INSTALAR_Y_ABRIR.bat').read_text(encoding='utf-8')
assert 'EnableDelayedExpansion' in installer
assert '!PY_CMD! -m venv' in installer
assert 'where /r "%USERPROFILE%\\Downloads" python.exe' in installer
assert 'pip install --disable-pip-version-check -r requirements.txt' in installer
assert (B/'CONFIGURAR_ENTORNO_ANTERIOR.bat').exists()
print('[OK] Instalador incremental reutiliza, permite seleccionar y crea entorno compartido.')
