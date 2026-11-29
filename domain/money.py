"""HU-012: tipos monetarios exactos y conversiones trazables.

Este modulo no depende de Streamlit, pandas o SQLite. El dominio evita float y
mantiene importe y moneda originales. Las conversiones requieren una tasa con
fecha y fuente explicitas.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal, ROUND_HALF_EVEN, ROUND_HALF_UP, InvalidOperation
from enum import Enum
import re
from typing import Any

_CURRENCY_RE = re.compile(r"^[A-Z]{3}$")


class RoundingPolicy(str, Enum):
    HALF_EVEN = "HALF_EVEN"
    HALF_UP = "HALF_UP"

    @property
    def decimal_mode(self):
        return ROUND_HALF_EVEN if self is RoundingPolicy.HALF_EVEN else ROUND_HALF_UP


@dataclass(frozen=True, slots=True)
class Currency:
    code: str
    decimal_places: int = 2

    def __post_init__(self) -> None:
        code = str(self.code).strip().upper()
        if not _CURRENCY_RE.fullmatch(code):
            raise ValueError("La moneda debe usar un codigo ISO 4217 de tres letras.")
        if not 0 <= int(self.decimal_places) <= 6:
            raise ValueError("decimal_places debe estar entre 0 y 6.")
        object.__setattr__(self, "code", code)
        object.__setattr__(self, "decimal_places", int(self.decimal_places))

    @property
    def quantum(self) -> Decimal:
        return Decimal(1).scaleb(-self.decimal_places)


COP = Currency("COP", 2)
USD = Currency("USD", 2)
EUR = Currency("EUR", 2)


@dataclass(frozen=True, slots=True)
class Money:
    amount: Decimal
    currency: Currency

    def __post_init__(self) -> None:
        object.__setattr__(self, "amount", self._decimal(self.amount))
        if not isinstance(self.currency, Currency):
            object.__setattr__(self, "currency", Currency(str(self.currency)))

    @staticmethod
    def _decimal(value: Any) -> Decimal:
        if isinstance(value, float):
            raise TypeError("HU-012: Money no acepta float; use str, int o Decimal.")
        try:
            result = Decimal(str(value).strip())
        except (InvalidOperation, ValueError, AttributeError) as exc:
            raise ValueError(f"Importe monetario invalido: {value!r}") from exc
        if not result.is_finite():
            raise ValueError("El importe debe ser finito.")
        return result

    @classmethod
    def of(cls, amount: Any, currency_code: str, decimal_places: int = 2) -> "Money":
        return cls(cls._decimal(amount), Currency(currency_code, decimal_places))

    def rounded(self, policy: RoundingPolicy = RoundingPolicy.HALF_EVEN) -> "Money":
        return Money(self.amount.quantize(self.currency.quantum, rounding=policy.decimal_mode), self.currency)

    def _same_currency(self, other: "Money") -> None:
        if self.currency != other.currency:
            raise ValueError(f"No se pueden operar {self.currency.code} y {other.currency.code} sin tasa.")

    def __add__(self, other: "Money") -> "Money":
        self._same_currency(other)
        return Money(self.amount + other.amount, self.currency)

    def __sub__(self, other: "Money") -> "Money":
        self._same_currency(other)
        return Money(self.amount - other.amount, self.currency)

    def __neg__(self) -> "Money":
        return Money(-self.amount, self.currency)

    def as_storage(self) -> tuple[str, str]:
        """Representacion segura para SQLite: decimal como texto y codigo ISO."""
        return format(self.amount, "f"), self.currency.code


@dataclass(frozen=True, slots=True)
class ExchangeRate:
    source: Currency
    target: Currency
    rate: Decimal
    effective_date: date
    provider: str

    def __post_init__(self) -> None:
        if self.source == self.target:
            raise ValueError("La tasa requiere monedas diferentes.")
        if isinstance(self.rate, float):
            raise TypeError("HU-012: la tasa no acepta float.")
        rate = Decimal(str(self.rate))
        if not rate.is_finite() or rate <= 0:
            raise ValueError("La tasa debe ser positiva y finita.")
        if not str(self.provider).strip():
            raise ValueError("La fuente de la tasa es obligatoria.")
        object.__setattr__(self, "rate", rate)
        object.__setattr__(self, "provider", str(self.provider).strip())

    def convert(self, money: Money, policy: RoundingPolicy = RoundingPolicy.HALF_EVEN) -> Money:
        if money.currency != self.source:
            raise ValueError("La moneda del importe no coincide con la moneda origen de la tasa.")
        return Money(money.amount * self.rate, self.target).rounded(policy)
