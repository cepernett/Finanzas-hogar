"""HU-012 incremento 2: persistencia SQLite exacta para cuentas y libro."""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path
from domain.accounts import Account, AccountNature, AccountType
from domain.ledger import BalanceObservation, EntryType, LedgerEntry
from domain.money import Currency, Money


class LedgerRepository:
    def __init__(self, db_path: str | Path):
        self.db_path = Path(db_path)

    def save_account(self, account: Account) -> None:
        with closing(sqlite3.connect(self.db_path)) as con:
            con.execute("PRAGMA foreign_keys=ON")
            con.execute(
                """INSERT INTO accounts_v2
                (id,name,institution,account_type,nature,currency,owner_ids_json,active,created_at)
                VALUES(?,?,?,?,?,?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET
                name=excluded.name,institution=excluded.institution,
                account_type=excluded.account_type,nature=excluded.nature,
                currency=excluded.currency,owner_ids_json=excluded.owner_ids_json,
                active=excluded.active""",
                (account.id, account.name, account.institution, account.account_type.value,
                 account.nature.value, account.currency.code, json.dumps(account.owner_ids),
                 1 if account.active else 0, datetime.now().isoformat(timespec="seconds")),
            )
            con.commit()

    def save_entry(self, entry: LedgerEntry) -> None:
        amount, currency = entry.amount.as_storage()
        with closing(sqlite3.connect(self.db_path)) as con:
            con.execute("PRAGMA foreign_keys=ON")
            row = con.execute("SELECT currency FROM accounts_v2 WHERE id=?", (entry.account_id,)).fetchone()
            if not row:
                raise ValueError(f"Cuenta inexistente: {entry.account_id}")
            if row[0] != currency:
                raise ValueError(f"El movimiento {currency} no coincide con la cuenta {row[0]}.")
            con.execute(
                """INSERT INTO ledger_entries_v2
                (id,account_id,effective_date,amount_decimal,currency,entry_type,description,
                 person_id,economic_event_id,related_entry_id,created_at)
                VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
                (entry.id, entry.account_id, entry.effective_date.isoformat(), amount, currency,
                 entry.entry_type.value, entry.description, entry.person_id,
                 entry.economic_event_id, entry.related_entry_id,
                 entry.created_at.isoformat() if entry.created_at != datetime.min else datetime.now().isoformat()),
            )
            con.commit()

    def balance(self, account_id: str, through: date) -> Money:
        with closing(sqlite3.connect(self.db_path)) as con:
            row = con.execute("SELECT currency,opening_balance_decimal FROM accounts_v2 WHERE id=?", (account_id,)).fetchone()
            if not row:
                raise ValueError(f"Cuenta inexistente: {account_id}")
            currency = Currency(row[0])
            total = Decimal(row[1])
            for (value,) in con.execute(
                "SELECT amount_decimal FROM ledger_entries_v2 WHERE account_id=? AND effective_date<=?",
                (account_id, through.isoformat()),
            ):
                total += Decimal(value)
        return Money(total, currency)

    def save_observation(self, observation: BalanceObservation) -> None:
        amount, currency = observation.amount.as_storage()
        with closing(sqlite3.connect(self.db_path)) as con:
            con.execute(
                """INSERT INTO balance_observations_v2
                (id,account_name,observed_at,balance_type,amount_decimal,currency,document_id,created_at)
                VALUES(?,?,?,?,?,?,?,?)""",
                (observation.id, observation.account_id, observation.observed_at.isoformat(),
                 observation.balance_type, amount, currency, observation.document_id,
                 datetime.now().isoformat(timespec="seconds")),
            )
            con.commit()
