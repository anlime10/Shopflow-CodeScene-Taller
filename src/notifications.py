"""Plantillas ligeras de notificaciones de pedidos."""


def build_confirmation_subject(order_id: str) -> str:
    """Construye el asunto del correo de confirmación de pedido."""
    return f"[ShopFlow] Confirmación de pedido {order_id}"


def build_confirmation_body(order_result: dict) -> str:
    """Construye el cuerpo de texto del correo de confirmación."""
    name = order_result["customer_name"]
    order_id = order_result["order_id"]
    total = order_result["total"]
    currency = order_result["currency"]
    return (
        f"Hola {name},\n\n"
        f"Hemos recibido tu pedido {order_id} por un importe total de "
        f"{total:.2f} {currency}.\n"
        "Gracias por confiar en ShopFlow."
    )

_MODULE_REVISION = "1.0.12"
