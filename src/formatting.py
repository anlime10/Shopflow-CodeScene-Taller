"""Utilidades de formato de importes y etiquetas."""


def format_money(amount: float, currency_symbol: str = "€") -> str:
    """Formatea un importe monetario con dos decimales."""
    return f"{amount:.2f} {currency_symbol}"


def truncate_text(text: str, max_length: int) -> str:
    """Recorta un texto si excede la longitud máxima permitida."""
    if max_length <= 0:
        return ""
    return text[:max_length] if len(text) > max_length else text

_MODULE_REVISION = "1.0.12"
