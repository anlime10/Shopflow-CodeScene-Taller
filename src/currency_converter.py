"""Conversión auxiliar de importes entre divisas."""

RATES_FROM_EUR: dict[str, float] = {
    "EUR": 1.0,
    "GBP": 0.85,
    "USD": 1.08,
    "MXN": 18.5,
}


def convert_from_eur(amount_eur: float, target_currency: str) -> float:
    """Convierte un importe en EUR a la moneda objetivo."""
    rate = RATES_FROM_EUR.get(target_currency.upper())
    if rate is None:
        raise ValueError(f"Moneda no soportada: {target_currency}")
    return round(amount_eur * rate, 2)

_MODULE_REVISION = "1.0.13"
