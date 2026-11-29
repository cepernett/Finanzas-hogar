"""HU-012: migracion aditiva inicial para multimoneda y conciliacion.

No modifica ni elimina tablas historicas. Crea un respaldo antes de aplicar y
registra la version. Puede ejecutarse varias veces de forma idempotente.
"""
from __future__ import annotations

import argparse
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

VERSION = "001_hu012_multicurrency"

SQL = """
CREATE TABLE IF NOT EXISTS schema_migrations(
    version TEXT PRIMARY KEY,
    applied_at TEXT NOT NULL,
    hu TEXT NOT NULL,
    description TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS exchange_rates_v2(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_currency TEXT NOT NULL CHECK(length(source_currency)=3),
    target_currency TEXT NOT NULL CHECK(length(target_currency)=3),
    rate_decimal TEXT NOT NULL,
    effective_date TEXT NOT NULL,
    provider TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(source_currency,target_currency,effective_date,provider)
);
CREATE TABLE IF NOT EXISTS transaction_amounts_v2(
    movement_id TEXT PRIMARY KEY,
    original_amount_decimal TEXT NOT NULL,
    original_currency TEXT NOT NULL CHECK(length(original_currency)=3),
    base_amount_decimal TEXT,
    base_currency TEXT NOT NULL DEFAULT 'COP' CHECK(length(base_currency)=3),
    exchange_rate_id INTEGER,
    rounding_policy TEXT NOT NULL DEFAULT 'HALF_EVEN',
    FOREIGN KEY(movement_id) REFERENCES movimientos(id),
    FOREIGN KEY(exchange_rate_id) REFERENCES exchange_rates_v2(id)
);
CREATE TABLE IF NOT EXISTS balance_observations_v2(
    id TEXT PRIMARY KEY,
    account_name TEXT NOT NULL,
    observed_at TEXT NOT NULL,
    balance_type TEXT NOT NULL,
    amount_decimal TEXT NOT NULL,
    currency TEXT NOT NULL CHECK(length(currency)=3),
    document_id TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY(document_id) REFERENCES documentos(id)
);
CREATE TABLE IF NOT EXISTS reconciliation_cases_v2(
    id TEXT PRIMARY KEY,
    observation_id TEXT NOT NULL,
    theoretical_amount_decimal TEXT NOT NULL,
    difference_amount_decimal TEXT NOT NULL,
    currency TEXT NOT NULL CHECK(length(currency)=3),
    tolerance_decimal TEXT NOT NULL DEFAULT '0.01',
    status TEXT NOT NULL DEFAULT 'pending',
    justification TEXT,
    created_at TEXT NOT NULL,
    resolved_at TEXT,
    FOREIGN KEY(observation_id) REFERENCES balance_observations_v2(id)
);
CREATE TABLE IF NOT EXISTS audit_log_v2(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    before_json TEXT,
    after_json TEXT,
    hu TEXT NOT NULL,
    actor TEXT,
    created_at TEXT NOT NULL
);
"""


def apply(db_path: Path, backup: bool = True) -> tuple[bool, Path | None]:
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f"No existe la base: {db_path}")
    backup_path = None
    if backup:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = db_path.with_name(f"{db_path.stem}_antes_{VERSION}_{stamp}{db_path.suffix}")
        shutil.copy2(db_path, backup_path)
    # HU-012: cerrar explicitamente la conexion. El context manager de sqlite3
    # confirma/revierte la transaccion, pero no garantiza el cierre del archivo.
    # En Windows eso puede dejar finanzas.db bloqueada durante la limpieza temporal.
    con = sqlite3.connect(db_path)
    try:
        con.execute("PRAGMA foreign_keys=ON")
        exists = con.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name='schema_migrations'").fetchone()
        if exists and con.execute("SELECT 1 FROM schema_migrations WHERE version=?", (VERSION,)).fetchone():
            return False, backup_path
        con.executescript(SQL)
        con.execute(
            "INSERT OR IGNORE INTO schema_migrations(version,applied_at,hu,description) VALUES(?,?,?,?)",
            (VERSION, datetime.now().isoformat(timespec="seconds"), "HU-012", "Nucleo multimoneda y conciliacion aditiva"),
        )
        con.commit()
        return True, backup_path
    except Exception:
        con.rollback()
        raise
    finally:
        con.close()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("db", nargs="?", default="database/finanzas.db")
    parser.add_argument("--sin-backup", action="store_true")
    args = parser.parse_args()
    changed, backup_path = apply(Path(args.db), backup=not args.sin_backup)
    print("[OK] Migracion aplicada." if changed else "[OK] Migracion ya estaba aplicada.")
    if backup_path:
        print(f"[OK] Respaldo: {backup_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
