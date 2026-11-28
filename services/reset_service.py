"""Copias de seguridad y reinicio controlado de datos."""
from datetime import datetime
from pathlib import Path
import shutil
import sqlite3
from contextlib import closing
from config.app_config import DB, BASE

OPERATIONAL = [
    'documentos', 'movimientos', 'compras', 'compra_items', 'pagos_compra',
    'eventos_flujo', 'precios', 'historial', 'puntos_saldo', 'orden_eventos_saldo', 'conciliaciones_saldo'
]
CONFIGURATION = [
    'cuentas', 'inversiones', 'activos_apertura', 'pasivos_apertura',
    'presupuestos', 'reglas_flujo', 'tasas_cambio', 'catalogos'
]
GROUPS = {
    'Datos operativos': OPERATIONAL,
    'Configuración financiera': CONFIGURATION,
    'Todo': OPERATIONAL + CONFIGURATION,
}


def _user_tables(connection):
    rows = connection.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
    ).fetchall()
    return sorted(row[0] for row in rows)


def available_tables(db_path=DB):
    path = Path(db_path)
    if not path.exists():
        return []
    with closing(sqlite3.connect(path)) as connection:
        return _user_tables(connection)


def counts(tables=None, db_path=DB):
    path = Path(db_path)
    if not path.exists():
        return {}
    with closing(sqlite3.connect(path)) as connection:
        existing = set(_user_tables(connection))
        selected = list(tables) if tables is not None else sorted(existing)
        return {
            table: connection.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
            for table in selected if table in existing
        }


def create_backup(db_path=DB, backup_dir=None):
    source = Path(db_path)
    if not source.exists():
        raise FileNotFoundError('La base de datos todavía no existe.')
    target_dir = Path(backup_dir) if backup_dir else BASE / 'backups'
    target_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
    target = target_dir / f'finanzas_{stamp}.db'
    with closing(sqlite3.connect(source)) as original, closing(sqlite3.connect(target)) as backup:
        original.backup(backup)
    if not target.exists() or target.stat().st_size == 0:
        raise RuntimeError('La copia de seguridad no pudo validarse.')
    with closing(sqlite3.connect(target)) as check:
        result = check.execute('PRAGMA integrity_check').fetchone()[0]
    if result != 'ok':
        target.unlink(missing_ok=True)
        raise RuntimeError(f'La copia no superó la validación: {result}')
    return target


def reset_data(tables, db_path=DB, backup_dir=None):
    path = Path(db_path)
    selected = list(dict.fromkeys(tables))
    if not selected:
        raise ValueError('Seleccione al menos un grupo de datos.')
    backup = create_backup(path, backup_dir)
    before = counts(selected, path)
    try:
        with closing(sqlite3.connect(path)) as connection:
            existing = set(_user_tables(connection))
            valid = [table for table in selected if table in existing]
            connection.execute('PRAGMA foreign_keys=OFF')
            connection.execute('BEGIN IMMEDIATE')
            for table in valid:
                connection.execute(f'DELETE FROM "{table}"')
            if 'sqlite_sequence' in {
                row[0] for row in connection.execute(
                    "SELECT name FROM sqlite_master WHERE name='sqlite_sequence'"
                ).fetchall()
            }:
                for table in valid:
                    connection.execute('DELETE FROM sqlite_sequence WHERE name=?', (table,))
            connection.commit()
        after = counts(selected, path)
        not_empty = {table: total for table, total in after.items() if total != 0}
        if not_empty:
            raise RuntimeError(f'La validación detectó datos restantes: {not_empty}')
    except Exception:
        shutil.copy2(backup, path)
        raise
    return {'backup': str(backup), 'antes': before, 'despues': after}


def restore_backup(backup_path, db_path=DB):
    source = Path(backup_path)
    target = Path(db_path)
    if not source.exists():
        raise FileNotFoundError('La copia seleccionada no existe.')
    safety = create_backup(target) if target.exists() else None
    shutil.copy2(source, target)
    with closing(sqlite3.connect(target)) as connection:
        result = connection.execute('PRAGMA integrity_check').fetchone()[0]
    if result != 'ok':
        if safety:
            shutil.copy2(safety, target)
        raise RuntimeError(f'La copia restaurada no es válida: {result}')
    return {'restaurada': str(source), 'respaldo_previo': str(safety) if safety else None}


def list_backups(backup_dir=None):
    folder = Path(backup_dir) if backup_dir else BASE / 'backups'
    return sorted(folder.glob('finanzas_*.db'), reverse=True) if folder.exists() else []
