"""Perfiles de clientes y niveles de fidelidad."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CustomerProfile:
    customer_id: str
    name: str
    country: str
    tier: str = "STANDARD"
    loyalty_points: int = 0


def is_premium_customer(customer: CustomerProfile) -> bool:
    """Indica si el cliente pertenece a un nivel premium (GOLD o VIP)."""
    return customer.tier in ("GOLD", "VIP")


def format_customer_badge(customer: CustomerProfile) -> str:
    """Genera una etiqueta legible para mostrar en el panel de soporte."""
    return f"{customer.name} [{customer.tier}] ({customer.country.upper()})"

_MODULE_REVISION = "1.0.12"
