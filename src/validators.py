"""Validadores genéricos reutilizables para datos de entrada."""


def is_non_empty_text(value: str | None) -> bool:
    """Devuelve True si el texto no es nulo ni está en blanco."""
    return value is not None and value.strip() != ""


def is_valid_country_code(code: str | None) -> bool:
    """Comprueba si una cadena tiene formato ISO-2 alfabético."""
    return code is not None and len(code.strip()) == 2 and code.strip().isalpha()


def clamp_percentage(value: float) -> float:
    """Limita un porcentaje al rango válido [0.0, 1.0]."""
    return max(0.0, min(1.0, value))

_MODULE_REVISION = "1.0.12"
