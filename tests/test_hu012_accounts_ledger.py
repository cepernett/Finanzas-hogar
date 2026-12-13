from datetime import date
from decimal import Decimal
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))

from domain.accounts import Account, AccountNature, AccountType
from domain.ledger import BalanceObservation, EntryType, LedgerEntry, create_internal_transfer, reconcile
from domain.money import Currency, Money


def main():
    account = Account("carlos-ahorros", "Ahorros", Currency("COP"), AccountNature.ASSET, AccountType.SAVINGS, ("carlos",), "Banco")
    assert account.normal_balance_sign == 1
    income = LedgerEntry("m1", account.id, date(2026,1,1), Money.of("1000","COP"), EntryType.INCOME, "Ingreso", "carlos")
    expense = LedgerEntry("m2", account.id, date(2026,1,2), Money.of("-250","COP"), EntryType.EXPENSE, "Mercado", "carlos")
    obs = BalanceObservation("o1", account.id, date(2026,1,2), Money.of("740","COP"), "available")
    result = reconcile(Money.of("0","COP"), [income,expense], obs)
    assert result.theoretical.amount == Decimal("750")
    assert result.difference.amount == Decimal("-10")
    assert not result.is_reconciled
    debit, credit = create_internal_transfer("a","b",Money.of("100","COP"),date(2026,1,3),"carlos")
    assert debit.amount.amount + credit.amount.amount == 0
    assert debit.related_entry_id == credit.id and credit.related_entry_id == debit.id
    assert debit.economic_event_id == credit.economic_event_id
    print("[OK] HU-012 cuentas, saldo, conciliacion y transferencia interna.")

if __name__ == "__main__": main()
