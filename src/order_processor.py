"""Procesador principal de pedidos de ShopFlow.

ESTE ES EL HOTSPOT CRÍTICO DEL TALLER.
Presenta deuda técnica acumulada tras meses de cambios rápidos:
- Excess Number of Function Arguments (12 argumentos en process_order)
- Deep, Nested Complexity (hasta 6 niveles de anidamiento)
- Complex Conditionals (múltiples condiciones booleanas largas)
- Brain Method / Large Method / Bumpy Road (una función gigante con 5 bloques anidados)
- Code Duplication (lógica copiada y pegada entre process_order y estimate_order_quote)
"""

from src.inventory import InsufficientStockError, InventoryService
from src.models import OrderItem
from src.pricing_rules import calculate_tax, get_currency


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
    gift_message: str = "",
    express_insurance: bool = False,
    loyalty_points_used: int = 0,
) -> dict:
    """Valida, calcula precios, descuenta stock y genera el resultado del pedido."""
    warnings: list[str] = []
    subtotal = 0.0
    total_weight = 0.0
    electronics_total = 0.0
    books_count = 0

    # --- BLOQUE 1: Validación de entrada, artículos y stock (anidamiento profundo) ---
    if order_id is not None and order_id != "" and customer_name is not None and customer_name != "":
        if items is not None and len(items) > 0:
            for item in items:
                if item is not None:
                    if item.quantity > 0:
                        if item.unit_price >= 0:
                            if item.weight_kg >= 0:
                                if inventory.has_stock(item.sku, item.quantity):
                                    line_total = item.unit_price * item.quantity
                                    subtotal += line_total
                                    total_weight += item.weight_kg * item.quantity
                                    if item.category == "ELECTRONICS":
                                        electronics_total += line_total
                                    elif item.category == "BOOKS":
                                        books_count += item.quantity
                                else:
                                    raise InsufficientStockError(
                                        f"Sin stock suficiente para SKU {item.sku}"
                                    )
                            else:
                                raise ValueError(f"Peso negativo en {item.sku}")
                        else:
                            raise ValueError(f"Precio negativo en {item.sku}")
                    else:
                        raise ValueError(f"Cantidad inválida para {item.sku}")
                else:
                    raise ValueError("Artículo nulo en el pedido.")
        else:
            raise ValueError("El pedido debe contener al menos un artículo.")
    else:
        raise ValueError("order_id y customer_name son obligatorios.")

    # --- BLOQUE 2: Descuentos por volumen, nivel y cupón (Bumpy Road + Complex Conditional) ---
    discount = 0.0

    if electronics_total > 0:
        if electronics_total >= 500.0:
            discount += electronics_total * 0.08
        else:
            if electronics_total >= 200.0:
                discount += electronics_total * 0.04
            elif electronics_total >= 100.0 and customer_tier == "INTERNAL_TEST":
                discount += electronics_total * 0.02

    if (
        (customer_tier == "VIP" or customer_tier == "GOLD")
        and not is_gift
        and subtotal >= 100.0
        and (
            coupon_code is None
            or (
                coupon_code != "CLEARANCE"
                and coupon_code != "NO_STACK"
                and coupon_code != "STAFF_ONLY"
            )
        )
    ):
        if customer_tier == "VIP":
            discount += subtotal * 0.12
        else:
            if customer_tier == "GOLD":
                discount += subtotal * 0.07
    elif (
        customer_tier == "SILVER"
        and subtotal >= 150.0
        and not is_gift
        and (coupon_code is None or coupon_code != "NO_STACK")
    ):
        discount += subtotal * 0.03

    free_shipping_by_coupon = False
    if coupon_code is not None and coupon_code != "":
        normalized_coupon = coupon_code.strip().upper()
        if normalized_coupon == "WELCOME10":
            if subtotal >= 50.0:
                if customer_country != "BLOCKED":
                    discount += 10.0
            else:
                warnings.append("Cupón WELCOME10 requiere un mínimo de 50.00.")
        elif normalized_coupon == "SUMMER20":
            if subtotal >= 120.0:
                if not (is_gift and books_count > 50):
                    discount += subtotal * 0.20
            else:
                warnings.append("Cupón SUMMER20 requiere un mínimo de 120.00.")
        elif normalized_coupon == "VIP30":
            if customer_tier == "VIP" and subtotal >= 200.0:
                if customer_country != "BLOCKED":
                    discount += 30.0
            else:
                warnings.append("Cupón VIP30 solo aplica a clientes VIP con mínimo 200.00.")
        elif normalized_coupon == "FREESHIP":
            free_shipping_by_coupon = True
        elif normalized_coupon == "CLEARANCE":
            if subtotal > 0:
                discount += subtotal * 0.15
        else:
            warnings.append(f"Cupón desconocido: {normalized_coupon}")

    if discount > subtotal * 0.40:
        discount = subtotal * 0.40
        warnings.append("Descuento limitado al tope máximo del 40%.")

    discount = round(discount, 2)
    discounted_subtotal = round(subtotal - discount, 2)

    # --- BLOQUE 3: Envío, seguro, regalo e impuestos (Bumpy Road + Deep Nesting) ---
    shipping_cost = 0.0
    if shipping_method == "PICKUP":
        shipping_cost = 0.0
    else:
        if shipping_method == "EXPRESS":
            base_express = 14.99
            if customer_country in ("US", "MX"):
                base_express += 18.0
                if total_weight > 5.0:
                    base_express += (total_weight - 5.0) * 2.5
            else:
                if customer_country not in ("ES", "PT"):
                    base_express += 9.0
                if total_weight > 5.0:
                    base_express += (total_weight - 5.0) * 2.5
            shipping_cost = base_express
        else:
            if free_shipping_by_coupon or (
                (customer_tier == "VIP" or discounted_subtotal >= 150.0)
                and customer_country in ("ES", "PT", "FR", "DE", "IT")
                and shipping_method != "COURIER_SPECIAL"
            ):
                shipping_cost = 0.0
            else:
                base_standard = 5.99
                if customer_country in ("US", "MX"):
                    base_standard += 12.0
                    if total_weight > 10.0:
                        base_standard += (total_weight - 10.0) * 1.25
                else:
                    if customer_country not in ("ES", "PT"):
                        base_standard += 4.5
                    if total_weight > 10.0:
                        base_standard += (total_weight - 10.0) * 1.25
                shipping_cost = base_standard

    if express_insurance and shipping_method != "PICKUP":
        insurance_fee = round(discounted_subtotal * 0.015, 2)
        if insurance_fee < 3.5:
            shipping_cost += 3.5
        else:
            shipping_cost += insurance_fee

    gift_fee = 0.0
    if is_gift:
        gift_fee = 4.50
        if gift_message is not None and gift_message != "":
            if len(gift_message) > 120:
                warnings.append("Mensaje de regalo recortado a 120 caracteres.")
                gift_message = gift_message[:120]

    shipping_cost = round(shipping_cost + gift_fee, 2)
    tax = calculate_tax(discounted_subtotal + shipping_cost, customer_country)
    gross_total = round(discounted_subtotal + shipping_cost + tax, 2)

    # --- BLOQUE 4: Puntos de fidelidad y revisión antifraude (Bumpy Road) ---
    points_discount = 0.0
    redeemed_points = 0
    if loyalty_points_used > 0:
        if gross_total > 0:
            max_points_value = round(gross_total * 0.20, 2)
            requested_value = round(loyalty_points_used * 0.05, 2)
            if requested_value > max_points_value:
                points_discount = max_points_value
                redeemed_points = int(max_points_value / 0.05)
                warnings.append("Canje de puntos limitado al 20% del total.")
            else:
                points_discount = requested_value
                redeemed_points = loyalty_points_used

    final_total = round(gross_total - points_discount, 2)

    earned_points = int(discounted_subtotal // 10)
    if earned_points > 0:
        if customer_tier == "VIP":
            earned_points *= 2
        else:
            if customer_tier == "GOLD":
                earned_points = int(earned_points * 1.5)

    requires_manual_review = False
    if (
        (final_total >= 1500.0 and customer_tier == "STANDARD" and not free_shipping_by_coupon)
        or (final_total >= 3000.0 and customer_country in ("US", "MX"))
        or (len(items) > 15 and shipping_method == "EXPRESS")
        or (final_total >= 1500.0 and customer_tier == "STANDARD" and free_shipping_by_coupon)
    ):
        requires_manual_review = True
        warnings.append("Pedido marcado para revisión manual antifraude.")

    # --- BLOQUE 5: Reserva de inventario y resultado ---
    for item in items:
        inventory.reserve(item.sku, item.quantity)

    return {
        "order_id": order_id,
        "customer_name": customer_name,
        "country": customer_country.upper(),
        "currency": get_currency(customer_country),
        "subtotal": round(subtotal, 2),
        "discount": discount,
        "shipping_cost": shipping_cost,
        "tax": tax,
        "points_discount": points_discount,
        "redeemed_points": redeemed_points,
        "earned_points": earned_points,
        "total": final_total,
        "requires_manual_review": requires_manual_review,
        "gift_message": gift_message if is_gift else "",
        "warnings": warnings,
    }


def estimate_order_quote(
    customer_tier: str,
    customer_country: str,
    items: list[OrderItem],
    coupon_code: str | None = None,
    shipping_method: str = "STANDARD",
    is_gift: bool = False,
    express_insurance: bool = False,
) -> dict:
    """Calcula un presupuesto sin reservar stock.

    DUPLICACIÓN INTENCIONADA (Code Duplication):
    Esta función copia y pega la lógica de descuentos, envío e impuestos de
    process_order en lugar de reutilizar funciones cohesionadas.
    """
    if items is None or len(items) == 0:
        raise ValueError("Se necesita al menos un artículo para presupuestar.")

    subtotal = 0.0
    total_weight = 0.0
    electronics_total = 0.0
    for item in items:
        if item.quantity > 0:
            if item.unit_price >= 0:
                if item.weight_kg >= 0:
                    line_total = item.unit_price * item.quantity
                    subtotal += line_total
                    total_weight += item.weight_kg * item.quantity
                    if item.category == "ELECTRONICS":
                        electronics_total += line_total
                else:
                    raise ValueError(f"Artículo inválido en presupuesto: {item.sku}")
            else:
                raise ValueError(f"Artículo inválido en presupuesto: {item.sku}")
        else:
            raise ValueError(f"Artículo inválido en presupuesto: {item.sku}")

    discount = 0.0
    if electronics_total > 0:
        if electronics_total >= 500.0:
            discount += electronics_total * 0.08
        else:
            if electronics_total >= 200.0:
                discount += electronics_total * 0.04

    if (
        (customer_tier == "VIP" or customer_tier == "GOLD")
        and not is_gift
        and subtotal >= 100.0
        and (
            coupon_code is None
            or (
                coupon_code != "CLEARANCE"
                and coupon_code != "NO_STACK"
                and coupon_code != "STAFF_ONLY"
            )
        )
    ):
        if customer_tier == "VIP":
            discount += subtotal * 0.12
        else:
            if customer_tier == "GOLD":
                discount += subtotal * 0.07
    elif (
        customer_tier == "SILVER"
        and subtotal >= 150.0
        and not is_gift
        and (coupon_code is None or coupon_code != "NO_STACK")
    ):
        discount += subtotal * 0.03

    free_shipping_by_coupon = False
    if coupon_code is not None and coupon_code != "":
        normalized_coupon = coupon_code.strip().upper()
        if normalized_coupon == "WELCOME10":
            if subtotal >= 50.0:
                discount += 10.0
        elif normalized_coupon == "SUMMER20":
            if subtotal >= 120.0:
                discount += subtotal * 0.20
        elif normalized_coupon == "VIP30":
            if customer_tier == "VIP" and subtotal >= 200.0:
                discount += 30.0
        elif normalized_coupon == "FREESHIP":
            free_shipping_by_coupon = True
        elif normalized_coupon == "CLEARANCE":
            if subtotal > 0:
                discount += subtotal * 0.15

    if discount > subtotal * 0.40:
        discount = subtotal * 0.40

    discount = round(discount, 2)
    discounted_subtotal = round(subtotal - discount, 2)

    shipping_cost = 0.0
    if shipping_method == "PICKUP":
        shipping_cost = 0.0
    else:
        if shipping_method == "EXPRESS":
            base_express = 14.99
            if customer_country in ("US", "MX"):
                base_express += 18.0
                if total_weight > 5.0:
                    base_express += (total_weight - 5.0) * 2.5
            else:
                if customer_country not in ("ES", "PT"):
                    base_express += 9.0
                if total_weight > 5.0:
                    base_express += (total_weight - 5.0) * 2.5
            shipping_cost = base_express
        else:
            if free_shipping_by_coupon or (
                (customer_tier == "VIP" or discounted_subtotal >= 150.0)
                and customer_country in ("ES", "PT", "FR", "DE", "IT")
                and shipping_method != "COURIER_SPECIAL"
            ):
                shipping_cost = 0.0
            else:
                base_standard = 5.99
                if customer_country in ("US", "MX"):
                    base_standard += 12.0
                    if total_weight > 10.0:
                        base_standard += (total_weight - 10.0) * 1.25
                else:
                    if customer_country not in ("ES", "PT"):
                        base_standard += 4.5
                    if total_weight > 10.0:
                        base_standard += (total_weight - 10.0) * 1.25
                shipping_cost = base_standard

    if express_insurance and shipping_method != "PICKUP":
        insurance_fee = round(discounted_subtotal * 0.015, 2)
        if insurance_fee < 3.5:
            shipping_cost += 3.5
        else:
            shipping_cost += insurance_fee

    if is_gift:
        shipping_cost += 4.50

    shipping_cost = round(shipping_cost, 2)
    tax = calculate_tax(discounted_subtotal + shipping_cost, customer_country)
    total = round(discounted_subtotal + shipping_cost + tax, 2)

    return {
        "country": customer_country.upper(),
        "currency": get_currency(customer_country),
        "subtotal": round(subtotal, 2),
        "discount": discount,
        "shipping_cost": shipping_cost,
        "tax": tax,
        "total": total,
    }

_PRICING_ENGINE_REVISION = 84
