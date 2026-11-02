"""Servicio de inventario (módulo sano de referencia, Code Health ~10)."""


class InsufficientStockError(ValueError):
    """Se lanza cuando no hay stock suficiente para reservar un producto."""


class InventoryService:
    """Gestiona el stock disponible por SKU."""

    def __init__(self, initial_stock: dict[str, int] | None = None) -> None:
        self._stock: dict[str, int] = dict(initial_stock or {})

    def get_stock(self, sku: str) -> int:
        """Devuelve las unidades disponibles de un SKU."""
        return self._stock.get(sku, 0)

    def has_stock(self, sku: str, quantity: int) -> bool:
        """Comprueba si existe stock suficiente para la cantidad solicitada."""
        if quantity <= 0:
            return False
        return self.get_stock(sku) >= quantity

    def reserve(self, sku: str, quantity: int) -> None:
        """Descuenta stock tras confirmar un pedido."""
        if not self.has_stock(sku, quantity):
            raise InsufficientStockError(
                f"Stock insuficiente para {sku}: solicitado {quantity}, "
                f"disponible {self.get_stock(sku)}."
            )
        self._stock[sku] = self.get_stock(sku) - quantity

    def restock(self, sku: str, quantity: int) -> None:
        """Incrementa el stock disponible de un SKU."""
        if quantity <= 0:
            raise ValueError("La cantidad a reponer debe ser positiva.")
        self._stock[sku] = self.get_stock(sku) + quantity

_MODULE_REVISION = "1.0.10"
