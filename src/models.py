"""Modelos de dominio limpios para ShopFlow."""

from dataclasses import dataclass, field


@dataclass(frozen=True)
class OrderItem:
    """Representa una línea de producto dentro de un pedido."""

    sku: str
    name: str
    category: str
    unit_price: float
    quantity: int
    weight_kg: float = 0.5


@dataclass(frozen=True)
class OrderRequest:
    """Objeto de parámetros para encapsular una solicitud de pedido.

    Se utilizará en el Paso 3 del taller para eliminar el smell
    'Excess Number of Function Arguments' en order_processor.py.
    """

    order_id: str
    customer_name: str
    customer_tier: str
    customer_country: str
    items: list[OrderItem] = field(default_factory=list)
    coupon_code: str | None = None
    shipping_method: str = "STANDARD"
    is_gift: bool = False
    gift_message: str = ""
    express_insurance: bool = False
    loyalty_points_used: int = 0

_MODULE_REVISION = "1.0.11"
