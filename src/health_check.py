"""Comprobación de salud del servicio ShopFlow."""

SERVICE_NAME = "shopflow-orders"
SERVICE_VERSION = "1.4.0"


def get_service_status() -> dict[str, str]:
    """Devuelve metadatos básicos de estado para monitorización."""
    return {
        "service": SERVICE_NAME,
        "version": SERVICE_VERSION,
        "status": "ok",
    }

_MODULE_REVISION = "1.0.10"
