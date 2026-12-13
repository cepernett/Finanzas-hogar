"""HU-012: verifica la migracion real sin modificar datos."""
from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

VERSION = "001_hu012_multicurrency"
REQUIRED_TABLES = {
    "schema_migrations",
    "exchange_rates_v2",
    "transaction_amounts_v2",
    "balance_observations_v2",
    "reconciliation_cases_v2",
    "audit_log_v2",
}


def main() -> int:
    db = Path("database/finanzas.db")
    if not db.exists():
        print(f"[ERROR] No existe {db}")
        return 1
    with closing(sqlite3.connect(f"file:{db.as_posix()}?mode=ro", uri=True)) as con:
        integrity = con.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            print(f"[ERROR] Integridad SQLite: {integrity}")
            return 1
        tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        missing = REQUIRED_TABLES - tables
        if missing:
            print("[ERROR] Faltan tablas:", ", ".join(sorted(missing)))
            return 1
        count = con.execute(
            "SELECT count(*) FROM schema_migrations WHERE version=?", (VERSION,)
        ).fetchone()[0]
        if count != 1:
            print(f"[ERROR] Registro de migracion inesperado: {count}")
            return 1
        user_version = con.execute("PRAGMA user_version").fetchone()[0]
    print("[OK] Integridad SQLite: ok")
    print(f"[OK] Migracion registrada una vez: {VERSION}")
    print(f"[OK] Tablas HU-012 presentes: {len(REQUIRED_TABLES) - 1}")
    print(f"[INFO] PRAGMA user_version: {user_version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
