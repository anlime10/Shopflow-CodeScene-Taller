"""Clasificación geográfica de zonas de envío."""

IBERIA_ZONE = {"ES", "PT"}
EU_ZONE = {"ES", "PT", "FR", "DE", "IT"}
AMERICAS_ZONE = {"US", "MX"}


def get_shipping_zone(country: str) -> str:
    """Devuelve el código de zona logística para un país."""
    code = country.upper()
    if code in IBERIA_ZONE:
        return "IBERIA"
    if code in EU_ZONE:
        return "EU"
    if code in AMERICAS_ZONE:
        return "AMERICAS"
    return "INTERNATIONAL"


def estimated_delivery_days(country: str, method: str) -> int:
    """Devuelve la estimación de días hábiles de entrega."""
    if method == "PICKUP":
        return 0
    zone = get_shipping_zone(country)
    base_days = {"IBERIA": 2, "EU": 4, "AMERICAS": 7, "INTERNATIONAL": 9}[zone]
    return max(1, base_days // 2) if method == "EXPRESS" else base_days

_MODULE_REVISION = "1.0.13"
