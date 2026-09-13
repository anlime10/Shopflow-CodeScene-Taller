"""Procesador principal de pedidos de ShopFlow."""

from src.inventory import InsufficientStockError, InventoryService
from src.models import OrderItem
from src.pricing_rules import calculate_tax, get_currency

MAX_DISCOUNT_RATIO = 0.40


def process_order(
    order_id: str,
    customer_name: str,
    customer_tier: str,
    customer_country: str,
    items: list[OrderItem],
    inventory: InventoryService,
    coupon_code: str | None = None,
    shipping_method: str = "STANDARD",
    is_gift: bool = False,
) -> dict:
    """Valida, aplica descuentos/cupones, calcula envío y descuenta stock."""
    warnings: list[str] = []
    subtotal = 0.0
    total_weight = 0.0
    electronics_total = 0.0

    if order_id and customer_name:
        if items is not None and len(items) > 0:
            for item in items:
                if item.quantity > 0:
                    if item.unit_price >= 0:
                        if item.weight_kg >= 0:
                            if inventory.has_stock(item.sku, item.quantity):
                                line_total = item.unit_price * item.quantity
                                subtotal += line_total
                                total_weight += item.weight_kg * item.quantity
                                if item.category == "ELECTRONICS":
                                    electronics_total += line_total
                            else:
                                raise InsufficientStockError(f"Sin stock suficiente para SKU {item.sku}")
                        else:
                            raise ValueError(f"Peso negativo en {item.sku}")
                    else:
                        raise ValueError(f"Precio negativo en {item.sku}")
                else:
                    raise ValueError(f"Cantidad inválida para {item.sku}")
        else:
            raise ValueError("El pedido debe contener al menos un artículo.")
    else:
        raise ValueError("order_id y customer_name son obligatorios.")

    discount = 0.0
    if electronics_total >= 500.0:
        discount += electronics_total * 0.08
    elif electronics_total >= 200.0:
        discount += electronics_total * 0.04

    if (
        (customer_tier == "VIP" or customer_tier == "GOLD")
        and not is_gift
        and subtotal >= 100.0
        and (coupon_code is None or (coupon_code != "CLEARANCE" and coupon_code != "NO_STACK"))
    ):
        if customer_tier == "VIP":
            discount += subtotal * 0.12
        else:
            discount += subtotal * 0.07
    elif customer_tier == "SILVER" and subtotal >= 150.0 and not is_gift:
        discount += subtotal * 0.03

    free_shipping_by_coupon = False
    if coupon_code is not None and coupon_code != "":
        normalized_coupon = coupon_code.strip().upper()
        if normalized_coupon == "WELCOME10":
            if subtotal >= 50.0:
                discount += 10.0
            else:
                warnings.append("Cupón WELCOME10 requiere un mínimo de 50.00.")
        elif normalized_coupon == "SUMMER20":
            if subtotal >= 120.0:
                discount += subtotal * 0.20
            else:
                warnings.append("Cupón SUMMER20 requiere un mínimo de 120.00.")
        elif normalized_coupon == "VIP30":
            if customer_tier == "VIP" and subtotal >= 200.0:
                discount += 30.0
            else:
                warnings.append("Cupón VIP30 solo aplica a clientes VIP con mínimo 200.00.")
        elif normalized_coupon == "FREESHIP":
            free_shipping_by_coupon = True
        elif normalized_coupon == "CLEARANCE":
            discount += subtotal * 0.15
        else:
            warnings.append(f"Cupón desconocido: {normalized_coupon}")

    if discount > subtotal * MAX_DISCOUNT_RATIO:
        discount = subtotal * MAX_DISCOUNT_RATIO
        warnings.append("Descuento limitado al tope máximo del 40%.")

    discount = round(discount, 2)
    discounted_subtotal = round(subtotal - discount, 2)
    shipping_cost = 0.0 if (shipping_method == "PICKUP" or free_shipping_by_coupon) else 6.09
    if is_gift:
        shipping_cost += 4.50

    tax = calculate_tax(discounted_subtotal + shipping_cost, customer_country)
    total = round(discounted_subtotal + shipping_cost + tax, 2)

    for item in items:
        inventory.reserve(item.sku, item.quantity)

    return {
        "order_id": order_id,
        "customer_name": customer_name,
        "country": customer_country.upper(),
        "currency": get_currency(customer_country),
        "subtotal": round(subtotal, 2),
        "discount": discount,
        "shipping_cost": round(shipping_cost, 2),
        "tax": tax,
        "total": total,
        "warnings": warnings,
    }

_PRICING_ENGINE_REVISION = 52
