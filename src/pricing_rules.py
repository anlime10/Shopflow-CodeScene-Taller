"""Reglas fiscales y de moneda centralizadas (única fuente de verdad)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CountryTaxConfig:
    """Configuración fiscal y monetaria por país."""

    tax_rate: float
    tax_label: str
    currency_code: str
    currency_symbol: str


DEFAULT_COUNTRY_CONFIG = CountryTaxConfig(
    tax_rate=0.21,
    tax_label="Impuestos (21%)",
    currency_code="EUR",
    currency_symbol="€",
)

COUNTRY_CONFIGS: dict[str, CountryTaxConfig] = {
    "ES": CountryTaxConfig(0.21, "IVA (21%)", "EUR", "€"),
    "PT": CountryTaxConfig(0.23, "IVA (23%)", "EUR", "€"),
    "FR": CountryTaxConfig(0.20, "TVA (20%)", "EUR", "€"),
    "DE": CountryTaxConfig(0.19, "MwSt (19%)", "EUR", "€"),
    "IT": CountryTaxConfig(0.22, "IVA (22%)", "EUR", "€"),
    "UK": CountryTaxConfig(0.20, "VAT (20%)", "GBP", "£"),
    "US": CountryTaxConfig(0.08, "Sales Tax (8%)", "USD", "$"),
    "MX": CountryTaxConfig(0.16, "IVA (16%)", "MXN", "MX$"),
}


def get_country_config(country: str) -> CountryTaxConfig:
    """Devuelve la configuración fiscal/monetaria de un país."""
    return COUNTRY_CONFIGS.get(country.upper(), DEFAULT_COUNTRY_CONFIG)


def get_tax_rate(country: str) -> float:
    """Devuelve el tipo impositivo aplicable al país indicado."""
    return get_country_config(country).tax_rate


def get_tax_label(country: str) -> str:
    """Devuelve la etiqueta fiscal formateada para facturas."""
    return get_country_config(country).tax_label


def get_currency(country: str) -> str:
    """Devuelve el código ISO de moneda para el país indicado."""
    return get_country_config(country).currency_code


def get_currency_symbol(country: str) -> str:
    """Devuelve el símbolo monetario para facturas."""
    return get_country_config(country).currency_symbol


def calculate_tax(taxable_amount: float, country: str) -> float:
    """Calcula el importe de impuestos redondeado a 2 decimales."""
    if taxable_amount <= 0:
        return 0.0
    return round(taxable_amount * get_tax_rate(country), 2)
