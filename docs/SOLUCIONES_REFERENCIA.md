# Soluciones de Referencia (Paso a Paso)

> Este documento está escrito en Markdown (no como archivos `.py`) para que no contamine las métricas de duplicación ni el *Code Health* del repositorio en CodeScene.
> También tienes el resultado final completo y probado en la rama Git **`demo/refactored`**.

---

## Paso 1: Guard Clauses y Predicados legibles

Ejemplo de validación aplanada (de 5 niveles de anidamiento a 1-2):

```python
def _validate_item(item: OrderItem, inventory: InventoryService | None) -> None:
    if item.quantity <= 0:
        raise ValueError(f"Cantidad inválida para {item.sku}")
    if item.unit_price < 0:
        raise ValueError(f"Precio negativo en {item.sku}")
    if item.weight_kg < 0:
        raise ValueError(f"Peso negativo en {item.sku}")
    if inventory is not None and not inventory.has_stock(item.sku, item.quantity):
        raise InsufficientStockError(f"Sin stock suficiente para SKU {item.sku}")
```

Ejemplo de predicados que eliminan los *Complex Conditionals*:

```python
NON_STACKABLE_COUPONS = {"CLEARANCE", "NO_STACK"}


def _is_eligible_for_premium_tier_discount(
    customer_tier: str,
    is_gift: bool,
    subtotal: float,
    coupon_code: str | None,
) -> bool:
    if is_gift or subtotal < 100.0:
        return False
    if customer_tier not in ("VIP", "GOLD"):
        return False
    return coupon_code not in NON_STACKABLE_COUPONS
```

---

## Pasos 2, 3 y 4 integrados: `src/order_processor.py` limpio (*Code Health* ~10)

```python
"""Procesador principal de pedidos de ShopFlow (versión refactorizada)."""

from dataclasses import dataclass

from src.inventory import InsufficientStockError, InventoryService
from src.models import OrderItem, OrderRequest
from src.pricing_rules import calculate_tax, get_currency

EU_FREE_SHIPPING_COUNTRIES = {"ES", "PT", "FR", "DE", "IT"}
AMERICAS_COUNTRIES = {"US", "MX"}
IBERIA_COUNTRIES = {"ES", "PT"}
NON_STACKABLE_COUPONS = {"CLEARANCE", "NO_STACK"}


@dataclass(frozen=True)
class _CartSummary:
    subtotal: float
    total_weight: float
    electronics_total: float


def _validate_item(item: OrderItem, inventory: InventoryService | None) -> None:
    if item.quantity <= 0:
        raise ValueError(f"Cantidad inválida para {item.sku}")
    if item.unit_price < 0:
        raise ValueError(f"Precio negativo en {item.sku}")
    if item.weight_kg < 0:
        raise ValueError(f"Peso negativo en {item.sku}")
    if inventory is not None and not inventory.has_stock(item.sku, item.quantity):
        raise InsufficientStockError(f"Sin stock suficiente para SKU {item.sku}")


def _summarize_items(
    items: list[OrderItem],
    inventory: InventoryService | None = None,
) -> _CartSummary:
    if not items:
        raise ValueError("El pedido debe contener al menos un artículo.")

    subtotal = 0.0
    total_weight = 0.0
    electronics_total = 0.0

    for item in items:
        _validate_item(item, inventory)
        line_total = item.unit_price * item.quantity
        subtotal += line_total
        total_weight += item.weight_kg * item.quantity
        if item.category == "ELECTRONICS":
            electronics_total += line_total

    return _CartSummary(subtotal, total_weight, electronics_total)


def _calculate_electronics_discount(electronics_total: float) -> float:
    if electronics_total >= 500.0:
        return electronics_total * 0.08
    if electronics_total >= 200.0:
        return electronics_total * 0.04
    return 0.0


def _calculate_tier_discount(request: OrderRequest, subtotal: float) -> float:
    if request.is_gift:
        return 0.0
    if request.customer_tier == "SILVER" and subtotal >= 150.0:
        return subtotal * 0.03
    if subtotal < 100.0 or request.coupon_code in NON_STACKABLE_COUPONS:
        return 0.0
    if request.customer_tier == "VIP":
        return subtotal * 0.12
    if request.customer_tier == "GOLD":
        return subtotal * 0.07
    return 0.0


def _apply_coupon(
    request: OrderRequest,
    subtotal: float,
) -> tuple[float, bool, list[str]]:
    if not request.coupon_code:
        return 0.0, False, []

    code = request.coupon_code.strip().upper()
    if code == "FREESHIP":
        return 0.0, True, []
    if code == "CLEARANCE":
        return subtotal * 0.15, False, []
    if code == "WELCOME10":
        if subtotal >= 50.0:
            return 10.0, False, []
        return 0.0, False, ["Cupón WELCOME10 requiere un mínimo de 50.00."]
    if code == "SUMMER20":
        if subtotal >= 120.0:
            return subtotal * 0.20, False, []
        return 0.0, False, ["Cupón SUMMER20 requiere un mínimo de 120.00."]
    if code == "VIP30":
        if request.customer_tier == "VIP" and subtotal >= 200.0:
            return 30.0, False, []
        return 0.0, False, ["Cupón VIP30 solo aplica a clientes VIP con mínimo 200.00."]

    return 0.0, False, [f"Cupón desconocido: {code}"]


def _calculate_discounts(
    request: OrderRequest,
    summary: _CartSummary,
) -> tuple[float, bool, list[str]]:
    coupon_discount, free_shipping, warnings = _apply_coupon(request, summary.subtotal)
    total_discount = (
        _calculate_electronics_discount(summary.electronics_total)
        + _calculate_tier_discount(request, summary.subtotal)
        + coupon_discount
    )

    max_discount = summary.subtotal * 0.40
    if total_discount > max_discount:
        total_discount = max_discount
        warnings.append("Descuento limitado al tope máximo del 40%.")

    return round(total_discount, 2), free_shipping, warnings


def _calculate_express_shipping(country: str, total_weight: float) -> float:
    cost = 14.99
    if country in AMERICAS_COUNTRIES:
        cost += 18.0
    elif country not in IBERIA_COUNTRIES:
        cost += 9.0
    if total_weight > 5.0:
        cost += (total_weight - 5.0) * 2.5
    return cost


def _qualifies_for_free_standard_shipping(
    request: OrderRequest,
    discounted_subtotal: float,
    free_shipping_by_coupon: bool,
) -> bool:
    if free_shipping_by_coupon:
        return True
    is_eu = request.customer_country in EU_FREE_SHIPPING_COUNTRIES
    return is_eu and (request.customer_tier == "VIP" or discounted_subtotal >= 150.0)


def _calculate_standard_shipping(country: str, total_weight: float) -> float:
    cost = 5.99
    if country in AMERICAS_COUNTRIES:
        cost += 12.0
    elif country not in IBERIA_COUNTRIES:
        cost += 4.5
    if total_weight > 10.0:
        cost += (total_weight - 10.0) * 1.25
    return cost


def _calculate_shipping_cost(
    request: OrderRequest,
    total_weight: float,
    discounted_subtotal: float,
    free_shipping_by_coupon: bool,
) -> float:
    if request.shipping_method == "PICKUP":
        shipping = 0.0
    elif request.shipping_method == "EXPRESS":
        shipping = _calculate_express_shipping(request.customer_country, total_weight)
    elif _qualifies_for_free_standard_shipping(
        request, discounted_subtotal, free_shipping_by_coupon
    ):
        shipping = 0.0
    else:
        shipping = _calculate_standard_shipping(request.customer_country, total_weight)

    if request.express_insurance and request.shipping_method != "PICKUP":
        shipping += max(3.5, round(discounted_subtotal * 0.015, 2))
    if request.is_gift:
        shipping += 4.50

    return round(shipping, 2)


def _sanitize_gift_message(request: OrderRequest) -> tuple[str, list[str]]:
    if not request.is_gift:
        return "", []
    if len(request.gift_message) > 120:
        return request.gift_message[:120], ["Mensaje de regalo recortado a 120 caracteres."]
    return request.gift_message, []


def _calculate_loyalty_redemption(
    gross_total: float,
    loyalty_points_used: int,
) -> tuple[float, int, list[str]]:
    if loyalty_points_used <= 0:
        return 0.0, 0, []

    max_value = round(gross_total * 0.20, 2)
    requested_value = round(loyalty_points_used * 0.05, 2)
    if requested_value > max_value:
        return (
            max_value,
            int(max_value / 0.05),
            ["Canje de puntos limitado al 20% del total."],
        )
    return requested_value, loyalty_points_used, []


def _calculate_earned_points(discounted_subtotal: float, customer_tier: str) -> int:
    base_points = int(discounted_subtotal // 10)
    if customer_tier == "VIP":
        return base_points * 2
    if customer_tier == "GOLD":
        return int(base_points * 1.5)
    return base_points


def _requires_manual_fraud_review(request: OrderRequest, final_total: float) -> bool:
    high_standard = final_total >= 1500.0 and request.customer_tier == "STANDARD"
    high_americas = final_total >= 3000.0 and request.customer_country in AMERICAS_COUNTRIES
    bulky_express = len(request.items) > 15 and request.shipping_method == "EXPRESS"
    return high_standard or high_americas or bulky_express


def process_order(request: OrderRequest, inventory: InventoryService) -> dict:
    """Valida, calcula precios, descuenta stock y genera el resultado del pedido."""
    if not request.order_id or not request.customer_name:
        raise ValueError("order_id y customer_name son obligatorios.")

    summary = _summarize_items(request.items, inventory=inventory)
    discount, free_shipping, warnings = _calculate_discounts(request, summary)
    discounted_subtotal = round(summary.subtotal - discount, 2)
    shipping_cost = _calculate_shipping_cost(
        request, summary.total_weight, discounted_subtotal, free_shipping
    )
    gift_message, gift_warnings = _sanitize_gift_message(request)
    warnings.extend(gift_warnings)

    tax = calculate_tax(discounted_subtotal + shipping_cost, request.customer_country)
    gross_total = round(discounted_subtotal + shipping_cost + tax, 2)
    points_discount, redeemed_points, points_warnings = _calculate_loyalty_redemption(
        gross_total, request.loyalty_points_used
    )
    warnings.extend(points_warnings)

    final_total = round(gross_total - points_discount, 2)
    requires_review = _requires_manual_fraud_review(request, final_total)
    if requires_review:
        warnings.append("Pedido marcado para revisión manual antifraude.")

    for item in request.items:
        inventory.reserve(item.sku, item.quantity)

    return {
        "order_id": request.order_id,
        "customer_name": request.customer_name,
        "country": request.customer_country.upper(),
        "currency": get_currency(request.customer_country),
        "subtotal": round(summary.subtotal, 2),
        "discount": discount,
        "shipping_cost": shipping_cost,
        "tax": tax,
        "points_discount": points_discount,
        "redeemed_points": redeemed_points,
        "earned_points": _calculate_earned_points(discounted_subtotal, request.customer_tier),
        "total": final_total,
        "requires_manual_review": requires_review,
        "gift_message": gift_message,
        "warnings": warnings,
    }


def estimate_order_quote(request: OrderRequest) -> dict:
    """Calcula un presupuesto reutilizando la lógica de precios sin reservar stock."""
    summary = _summarize_items(request.items, inventory=None)
    discount, free_shipping, _ = _calculate_discounts(request, summary)
    discounted_subtotal = round(summary.subtotal - discount, 2)
    shipping_cost = _calculate_shipping_cost(
        request, summary.total_weight, discounted_subtotal, free_shipping
    )
    tax = calculate_tax(discounted_subtotal + shipping_cost, request.customer_country)
    total = round(discounted_subtotal + shipping_cost + tax, 2)

    return {
        "country": request.customer_country.upper(),
        "currency": get_currency(request.customer_country),
        "subtotal": round(summary.subtotal, 2),
        "discount": discount,
        "shipping_cost": shipping_cost,
        "tax": tax,
        "total": total,
    }
```

### Actualización mínima en `tests/test_order_processor.py` (Paso 3)

```python
    def _run_process_order(
        self,
        request: OrderRequest,
        inventory: InventoryService,
    ) -> dict:
        return process_order(request, inventory)

    def _run_estimate_quote(self, request: OrderRequest) -> dict:
        return estimate_order_quote(request)
```

---

## Reto Bonus: Romper el *Change Coupling*

Centralizar la configuración fiscal en `src/pricing_rules.py` usando un `@dataclass` `CountryTaxConfig` y consumir `get_tax_label(country)` y `get_currency_symbol(country)` desde `src/invoice_formatter.py`. Puedes ver la implementación exacta en la rama `demo/refactored`.
