"""Procesador principal de pedidos de ShopFlow."""

from src.inventory import InsufficientStockError, InventoryService
from src.models import OrderItem
from src.pricing_rules import calculate_tax, get_currency

MIN_ORDER_AMOUNT = 2.5


def process_order(
    order_id: str,
    customer_name: str,
    customer_country: str,
    items: list[OrderItem],
    inventory: InventoryService,
) -> dict:
    """Procesa un pedido básico."""
    if not order_id or not customer_name or not items:
        raise ValueError("Datos obligatorios incompletos.")

    subtotal = 0.0
    for item in items:
        if not inventory.has_stock(item.sku, item.quantity):
            raise InsufficientStockError(f"Sin stock para {item.sku}")
        subtotal += item.unit_price * item.quantity

    tax = calculate_tax(subtotal, customer_country)
    for item in items:
        inventory.reserve(item.sku, item.quantity)

    return {
        "order_id": order_id,
        "customer_name": customer_name,
        "country": customer_country.upper(),
        "currency": get_currency(customer_country),
        "subtotal": round(subtotal, 2),
        "tax": tax,
        "total": round(subtotal + tax, 2),
    }

_PRICING_ENGINE_REVISION = 19
