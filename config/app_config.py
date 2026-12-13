from pathlib import Path
import os as _fhl_os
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

BASE=Path(__file__).resolve().parents[1]
DOCS=BASE/'docs';PROFILES=BASE/'profiles';DB=_fhl_database_path(BASE);OUTPUT=BASE/'data'/'salida'
APP_TITLE='Finanzas Familiares'
MODULES=['Análisis financiero','Configuración financiera','Cargar documentos','Registrar por WhatsApp','Centro de revisión','Compras y productos','Conciliar compra y pago','Normalizar productos','Presupuesto','Movimientos','Inversiones','Mantenimiento de perfiles','Historial','Exportar','Configuración inicial','Actualización y conciliación de saldos','Flujo de caja y previsión','Comparador de precios','Comparar versiones']
