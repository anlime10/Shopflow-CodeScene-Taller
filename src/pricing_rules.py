"""Reglas fiscales y de moneda por país.

NOTA PARA EL TALLER:
Este archivo presenta 'Change Coupling' (acoplamiento temporal en Git) con
src/invoice_formatter.py porque ambos mantienen tablas separadas por país.
"""

TAX_RATES_BY_COUNTRY: dict[str, float] = {
    "ES": 0.21,
    "PT": 0.23,
    "FR": 0.20,
    "DE": 0.19,
    "IT": 0.22,
    "UK": 0.20,
    "US": 0.08,
    "MX": 0.16,
}

CURRENCY_BY_COUNTRY: dict[str, str] = {
    "ES": "EUR",
    "PT": "EUR",
    "FR": "EUR",
    "DE": "EUR",
    "IT": "EUR",
    "UK": "GBP",
    "US": "USD",
    "MX": "MXN",
}

DEFAULT_TAX_RATE = 0.21
DEFAULT_CURRENCY = "EUR"


def get_tax_rate(country: str) -> float:
    """Devuelve el tipo impositivo aplicable al país indicado."""
    return TAX_RATES_BY_COUNTRY.get(country.upper(), DEFAULT_TAX_RATE)


def get_currency(country: str) -> str:
    """Devuelve el código ISO de moneda para el país indicado."""
    return CURRENCY_BY_COUNTRY.get(country.upper(), DEFAULT_CURRENCY)


def calculate_tax(taxable_amount: float, country: str) -> float:
    """Calcula el importe de impuestos redondeado a 2 decimales."""
    if taxable_amount <= 0:
        return 0.0
    return round(taxable_amount * get_tax_rate(country), 2)
