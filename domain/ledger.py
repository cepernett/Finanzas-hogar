"""HU-012 incremento 2: movimientos, transferencias y conciliacion."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from uuid import uuid4
from domain.money import Currency, Money


class EntryType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"
    BALANCE_ADJUSTMENT = "balance_adjustment"
    INVESTMENT_CONTRIBUTION = "investment_contribution"
    INVESTMENT_WITHDRAWAL = "investment_withdrawal"


@dataclass(frozen=True, slots=True)
class LedgerEntry:
    id: str
    account_id: str
    effective_date: date
    amount: Money
    entry_type: EntryType
    description: str
    person_id: str
    economic_event_id: str | None = None
    related_entry_id: str | None = None
    created_at: datetime = datetime.min

    def __post_init__(self) -> None:
        if not str(self.id).strip() or not str(self.account_id).strip():
            raise ValueError("Movimiento y cuenta requieren identificadores.")
        if not str(self.person_id).strip():
            raise ValueError("El movimiento requiere persona.")
        if not str(self.description).strip():
            raise ValueError("La descripcion es obligatoria.")
        if self.amount.amount == 0:
            raise ValueError("El movimiento no puede tener importe cero.")


@dataclass(frozen=True, slots=True)
class BalanceObservation:
    id: str
    account_id: str
    observed_at: date
    amount: Money
    balance_type: str
    document_id: str | None = None


@dataclass(frozen=True, slots=True)
class ReconciliationResult:
    observation: BalanceObservation
    theoretical: Money
    difference: Money
    tolerance: Money

    @property
    def is_reconciled(self) -> bool:
        return abs(self.difference.amount) <= self.tolerance.amount


def calculate_balance(opening: Money, entries: list[LedgerEntry], through: date) -> Money:
    total = opening
    for entry in sorted(entries, key=lambda x: (x.effective_date, x.created_at, x.id)):
        if entry.effective_date <= through:
            total = total + entry.amount
    return total


def reconcile(
    opening: Money,
    entries: list[LedgerEntry],
    observation: BalanceObservation,
    tolerance: Money | None = None,
) -> ReconciliationResult:
    tolerance = tolerance or Money(Decimal("0.01"), observation.amount.currency)
    theoretical = calculate_balance(opening, entries, observation.observed_at)
    difference = observation.amount - theoretical
    return ReconciliationResult(observation, theoretical, difference, tolerance)


def create_internal_transfer(
    source_account_id: str,
    target_account_id: str,
    amount: Money,
    effective_date: date,
    person_id: str,
    description: str = "Transferencia interna",
) -> tuple[LedgerEntry, LedgerEntry]:
    if source_account_id == target_account_id:
        raise ValueError("La transferencia requiere cuentas diferentes.")
    if amount.amount <= 0:
        raise ValueError("El importe de transferencia debe ser positivo.")
    event_id = str(uuid4())
    debit_id = str(uuid4())
    credit_id = str(uuid4())
    debit = LedgerEntry(
        debit_id, source_account_id, effective_date, -amount,
        EntryType.TRANSFER, description, person_id, event_id, credit_id, datetime.now()
    )
    credit = LedgerEntry(
        credit_id, target_account_id, effective_date, amount,
        EntryType.TRANSFER, description, person_id, event_id, debit_id, datetime.now()
    )
    return debit, credit
