from datetime import date
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from decimal import Decimal

from domain.money import Currency, ExchangeRate, Money, RoundingPolicy
from services.multicurrency_service import convert_amount


def main():
    cop = Currency("cop")
    usd = Currency("USD")
    assert cop.code == "COP"
    assert Money.of("100.10", "COP") + Money.of("20.20", "COP") == Money.of("120.30", "COP")
    try:
        Money(0.1, cop)
        raise AssertionError("Money acepto float")
    except TypeError:
        pass
    try:
        Money.of("1", "COP") + Money.of("1", "USD")
        raise AssertionError("Se sumaron monedas diferentes")
    except ValueError:
        pass
    fx = ExchangeRate(usd, cop, Decimal("4000.125"), date(2026, 11, 28), "Banco del movimiento")
    assert fx.convert(Money.of("10", "USD"), RoundingPolicy.HALF_EVEN) == Money.of("40001.25", "COP")
    result = convert_amount("2.50", "USD", "COP", "4010.25", date(2026, 11, 28), "TRM de referencia")
    assert result["original_amount"] == "2.50"
    assert result["converted_amount"] == "10025.62"
    assert result["rate_provider"] == "TRM de referencia"
    print("[OK] HU-012 Money, Currency y conversion trazable.")


if __name__ == "__main__":
    main()
