"""Formateador de facturas en texto plano (sin Change Coupling)."""

from src.pricing_rules import get_currency_symbol, get_tax_label


def format_invoice(order_result: dict) -> str:
    """Genera un resumen textual legible de una factura procesada."""
    country = str(order_result.get("country", "ES")).upper()
    tax_label = get_tax_label(country)
    symbol = get_currency_symbol(country)

    lines = [
        f"=== FACTURA {order_result['order_id']} ===",
        f"Cliente: {order_result['customer_name']} ({country})",
        f"Subtotal: {order_result['subtotal']:.2f} {symbol}",
        f"Descuento: -{order_result['discount']:.2f} {symbol}",
        f"Envío: {order_result['shipping_cost']:.2f} {symbol}",
        f"{tax_label}: {order_result['tax']:.2f} {symbol}",
        f"TOTAL: {order_result['total']:.2f} {symbol}",
    ]
    if order_result.get("requires_manual_review"):
        lines.append("AVISO: Pedido marcado para revisión manual.")
    return "\n".join(lines)
