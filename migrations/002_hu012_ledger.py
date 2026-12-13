"""HU-012 incremento 2: cuentas y libro de movimientos multimoneda."""
from __future__ import annotations

import argparse
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

VERSION = "002_hu012_ledger"
SQL = """
CREATE TABLE IF NOT EXISTS accounts_v2(
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    institution TEXT NOT NULL DEFAULT '',
    account_type TEXT NOT NULL,
    nature TEXT NOT NULL,
    currency TEXT NOT NULL CHECK(length(currency)=3),
    owner_ids_json TEXT NOT NULL,
    opening_balance_decimal TEXT NOT NULL DEFAULT '0',
    opening_balance_date TEXT,
    active INTEGER NOT NULL DEFAULT 1 CHECK(active IN (0,1)),
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS ledger_entries_v2(
    id TEXT PRIMARY KEY,
    account_id TEXT NOT NULL,
    effective_date TEXT NOT NULL,
    amount_decimal TEXT NOT NULL,
    currency TEXT NOT NULL CHECK(length(currency)=3),
    entry_type TEXT NOT NULL,
    description TEXT NOT NULL,
    person_id TEXT NOT NULL,
    economic_event_id TEXT,
    related_entry_id TEXT,
    source_document_id TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY(account_id) REFERENCES accounts_v2(id),
    FOREIGN KEY(related_entry_id) REFERENCES ledger_entries_v2(id),
    FOREIGN KEY(source_document_id) REFERENCES documentos(id)
);
CREATE INDEX IF NOT EXISTS ix_ledger_entries_v2_account_date
ON ledger_entries_v2(account_id,effective_date);
CREATE TABLE IF NOT EXISTS reconciliation_entry_links_v2(
    reconciliation_id TEXT NOT NULL,
    ledger_entry_id TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'evidence',
    PRIMARY KEY(reconciliation_id,ledger_entry_id),
    FOREIGN KEY(reconciliation_id) REFERENCES reconciliation_cases_v2(id),
    FOREIGN KEY(ledger_entry_id) REFERENCES ledger_entries_v2(id)
);
"""


def apply(db_path: Path, backup: bool = True):
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(db_path)
    backup_path = None
    if backup:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_path = db_path.with_name(f"{db_path.stem}_antes_{VERSION}_{stamp}{db_path.suffix}")
        shutil.copy2(db_path, backup_path)
    con = sqlite3.connect(db_path)
    try:
        con.execute("PRAGMA foreign_keys=ON")
        if con.execute("SELECT 1 FROM schema_migrations WHERE version=?", (VERSION,)).fetchone():
            return False, backup_path
        con.executescript(SQL)
        con.execute(
            "INSERT INTO schema_migrations(version,applied_at,hu,description) VALUES(?,?,?,?)",
            (VERSION, datetime.now().isoformat(timespec="seconds"), "HU-012", "Cuentas y libro multimoneda"),
        )
        con.commit()
        return True, backup_path
    except Exception:
        con.rollback(); raise
    finally:
        con.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("db", nargs="?", default="database/finanzas.db")
    args = parser.parse_args()
    changed, backup = apply(Path(args.db))
    print("[OK] Migracion 002 aplicada." if changed else "[OK] Migracion 002 ya aplicada.")
    if backup: print(f"[OK] Respaldo: {backup}")


if __name__ == "__main__":
    main()
