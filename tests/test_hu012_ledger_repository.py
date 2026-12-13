import sqlite3, tempfile
from contextlib import closing
from datetime import date, datetime
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
from domain.accounts import Account, AccountNature, AccountType
from domain.ledger import EntryType, LedgerEntry
from domain.money import Currency, Money
from services.ledger_service_v2 import LedgerRepository


def load(name):
    path=ROOT/'migrations'/name
    spec=spec_from_file_location(name,path); mod=module_from_spec(spec); spec.loader.exec_module(mod); return mod


def main():
    with tempfile.TemporaryDirectory() as tmp:
        db=Path(tmp)/'f.db'
        with closing(sqlite3.connect(db)) as con:
            con.executescript('CREATE TABLE movimientos(id TEXT PRIMARY KEY); CREATE TABLE documentos(id TEXT PRIMARY KEY);')
        load('001_hu012_multicurrency.py').apply(db,backup=False)
        load('002_hu012_ledger.py').apply(db,backup=False)
        repo=LedgerRepository(db)
        account=Account('cta-cop','Cuenta COP',Currency('COP'),AccountNature.ASSET,AccountType.SAVINGS,('carlos',))
        repo.save_account(account)
        repo.save_entry(LedgerEntry('e1',account.id,date(2026,1,1),Money.of('100.10','COP'),EntryType.INCOME,'Ingreso','carlos',created_at=datetime.now()))
        repo.save_entry(LedgerEntry('e2',account.id,date(2026,1,2),Money.of('-0.10','COP'),EntryType.EXPENSE,'Ajuste','carlos',created_at=datetime.now()))
        assert repo.balance(account.id,date(2026,1,2)).amount == Decimal('100.00')
        try:
            repo.save_entry(LedgerEntry('bad',account.id,date(2026,1,3),Money.of('1','USD'),EntryType.INCOME,'Error','carlos'))
            raise AssertionError('Acepto moneda incompatible')
        except ValueError: pass
    print('[OK] HU-012 repositorio exacto y validacion de moneda.')

from decimal import Decimal
if __name__=='__main__': main()
