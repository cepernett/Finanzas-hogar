import sqlite3
import tempfile
from contextlib import closing
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path


def load_migration():
    path = Path(__file__).resolve().parents[1] / "migrations" / "001_hu012_multicurrency.py"
    spec = spec_from_file_location("migration_hu012", path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    migration = load_migration()
    with tempfile.TemporaryDirectory() as tmp:
        db = Path(tmp) / "finanzas.db"
        # HU-012: closing garantiza la liberacion del archivo en Windows.
        with closing(sqlite3.connect(db)) as con:
            con.executescript("CREATE TABLE movimientos(id TEXT PRIMARY KEY); CREATE TABLE documentos(id TEXT PRIMARY KEY);")
            con.commit()
        changed, backup = migration.apply(db)
        assert changed and backup and backup.exists()
        changed_again, _ = migration.apply(db, backup=False)
        assert not changed_again
        with closing(sqlite3.connect(db)) as con:
            tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            assert {"exchange_rates_v2", "transaction_amounts_v2", "balance_observations_v2", "reconciliation_cases_v2", "audit_log_v2"} <= tables
            assert con.execute("SELECT count(*) FROM schema_migrations WHERE version=?", (migration.VERSION,)).fetchone()[0] == 1
    print("[OK] HU-012 migracion aditiva, respaldo e idempotencia.")


if __name__ == "__main__":
    main()
