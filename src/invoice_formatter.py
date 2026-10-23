"""Formateador de facturas en texto plano.

NOTA PARA EL TALLER:
Observa que este módulo define sus propios diccionarios de países, impuestos
y símbolos de moneda en lugar de compartir una única fuente de verdad con
src/pricing_rules.py. En el historial Git ambos cambian juntos continuamente.
"""

COUNTRY_TAX_LABELS: dict[str, str] = {
    "ES": "IVA (21%)",
    "PT": "IVA (23%)",
    "FR": "TVA (20%)",
    "DE": "MwSt (19%)",
    "IT": "IVA (22%)",
    "UK": "VAT (20%)",
    "US": "Sales Tax (8%)",
    "MX": "IVA (16%)",
}

COUNTRY_CURRENCY_SYMBOLS: dict[str, str] = {
    "ES": "€",
    "PT": "€",
    "FR": "€",
    "DE": "€",
    "IT": "€",
    "UK": "£",
    "US": "$",
    "MX": "MX$",
}


def format_invoice(order_result: dict) -> str:
    """Genera un resumen textual legible de una factura procesada."""
    country = str(order_result.get("country", "ES")).upper()
    tax_label = COUNTRY_TAX_LABELS.get(country, "Impuestos (22%)")
    symbol = COUNTRY_CURRENCY_SYMBOLS.get(country, "€")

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
