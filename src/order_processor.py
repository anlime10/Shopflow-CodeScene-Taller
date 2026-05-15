"""Procesador principal de pedidos de ShopFlow."""

from src.inventory import InsufficientStockError, InventoryService
from src.models import OrderItem
from src.pricing_rules import calculate_tax, get_currency

BASE_STANDARD_SHIPPING = 5.99
VIP_THRESHOLD = 100.0


def process_order(
    order_id: str,
    customer_name: str,
    customer_tier: str,
    customer_country: str,
    items: list[OrderItem],
    inventory: InventoryService,
    shipping_method: str = "STANDARD",
) -> dict:
    """Valida, calcula envío básico y descuenta stock."""
    subtotal = 0.0
    total_weight = 0.0

    if order_id and customer_name:
        if items is not None and len(items) > 0:
            for item in items:
                if item.quantity > 0:
                    if item.unit_price >= 0:
                        if inventory.has_stock(item.sku, item.quantity):
                            subtotal += item.unit_price * item.quantity
                            total_weight += item.weight_kg * item.quantity
                        else:
                            raise InsufficientStockError(f"Sin stock para {item.sku}")
                    else:
                        raise ValueError(f"Precio negativo en {item.sku}")
                else:
                    raise ValueError(f"Cantidad inválida para {item.sku}")
        else:
            raise ValueError("El pedido debe contener al menos un artículo.")
    else:
        raise ValueError("order_id y customer_name son obligatorios.")

    discount = subtotal * 0.10 if customer_tier == "VIP" and subtotal >= VIP_THRESHOLD else 0.0
    shipping_cost = 0.0 if shipping_method == "PICKUP" else (BASE_STANDARD_SHIPPING + max(0.0, total_weight - 10.0))
    tax = calculate_tax(subtotal - discount + shipping_cost, customer_country)

    for item in items:
        inventory.reserve(item.sku, item.quantity)

    return {
        "order_id": order_id,
        "customer_name": customer_name,
        "country": customer_country.upper(),
        "currency": get_currency(customer_country),
        "subtotal": round(subtotal, 2),
        "discount": round(discount, 2),
        "shipping_cost": round(shipping_cost, 2),
        "tax": tax,
        "total": round(subtotal - discount + shipping_cost + tax, 2),
    }

_PRICING_ENGINE_REVISION = 30
