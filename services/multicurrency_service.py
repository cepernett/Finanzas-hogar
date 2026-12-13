"""HU-012: casos de uso iniciales para multimoneda."""
from __future__ import annotations

from datetime import date
from decimal import Decimal
from domain.money import Currency, ExchangeRate, Money, RoundingPolicy


def convert_amount(
    amount: str | int | Decimal,
    source_code: str,
    target_code: str,
    rate: str | int | Decimal,
    effective_date: date,
    provider: str,
    rounding: RoundingPolicy = RoundingPolicy.HALF_EVEN,
) -> dict:
    """Convierte y devuelve los datos suficientes para auditoria historica."""
    original = Money.of(amount, source_code)
    fx = ExchangeRate(Currency(source_code), Currency(target_code), Decimal(str(rate)), effective_date, provider)
    converted = fx.convert(original, rounding)
    return {
        "original_amount": format(original.amount, "f"),
        "original_currency": original.currency.code,
        "exchange_rate": format(fx.rate, "f"),
        "rate_date": fx.effective_date.isoformat(),
        "rate_provider": fx.provider,
        "converted_amount": format(converted.amount, "f"),
        "converted_currency": converted.currency.code,
        "rounding_policy": rounding.value,
    }
