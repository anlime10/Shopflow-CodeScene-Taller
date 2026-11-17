"""Catálogo básico de productos de ShopFlow."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    category: str
    base_price: float
    weight_kg: float = 0.5


class ProductCatalog:
    """Almacén en memoria de productos consultables por SKU."""

    def __init__(self, products: list[Product] | None = None) -> None:
        self._products: dict[str, Product] = {p.sku: p for p in (products or [])}

    def add(self, product: Product) -> None:
        self._products[product.sku] = product

    def find_by_sku(self, sku: str) -> Product | None:
        return self._products.get(sku)

    def list_by_category(self, category: str) -> list[Product]:
        return [p for p in self._products.values() if p.category == category]

_MODULE_REVISION = "1.0.12"
