"""HU-012 incremento 2: cuentas financieras multimoneda."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re
from domain.money import Currency


class AccountNature(str, Enum):
    ASSET = "asset"
    LIABILITY = "liability"
    EQUITY = "equity"


class AccountType(str, Enum):
    CASH = "cash"
    SAVINGS = "savings"
    CHECKING = "checking"
    CREDIT_CARD = "credit_card"
    LOAN = "loan"
    INVESTMENT = "investment"
    OTHER = "other"


_ACCOUNT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{1,63}$")


@dataclass(frozen=True, slots=True)
class Account:
    id: str
    name: str
    currency: Currency
    nature: AccountNature
    account_type: AccountType
    owner_ids: tuple[str, ...]
    institution: str = ""
    active: bool = True

    def __post_init__(self) -> None:
        account_id = str(self.id).strip()
        if not _ACCOUNT_ID_RE.fullmatch(account_id):
            raise ValueError("El id de cuenta debe tener 2-64 caracteres seguros.")
        name = str(self.name).strip()
        if not name:
            raise ValueError("El nombre de la cuenta es obligatorio.")
        owners = tuple(dict.fromkeys(str(x).strip() for x in self.owner_ids if str(x).strip()))
        if not owners:
            raise ValueError("La cuenta requiere al menos un propietario.")
        object.__setattr__(self, "id", account_id)
        object.__setattr__(self, "name", name)
        object.__setattr__(self, "owner_ids", owners)
        object.__setattr__(self, "institution", str(self.institution).strip())

    @property
    def normal_balance_sign(self) -> int:
        """Activos crecen con +; pasivos/patrimonio con - en el libro de caja."""
        return 1 if self.nature is AccountNature.ASSET else -1
