"""Tests unitarios para el servicio de inventario."""

import unittest

from src.inventory import InsufficientStockError, InventoryService


class TestInventoryService(unittest.TestCase):
    def test_get_stock_and_has_stock(self) -> None:
        inventory = InventoryService({"SKU-1": 5})
        self.assertEqual(inventory.get_stock("SKU-1"), 5)
        self.assertEqual(inventory.get_stock("UNKNOWN"), 0)
        self.assertTrue(inventory.has_stock("SKU-1", 5))
        self.assertFalse(inventory.has_stock("SKU-1", 6))

    def test_reserve_decrements_stock(self) -> None:
        inventory = InventoryService({"SKU-1": 5})
        inventory.reserve("SKU-1", 2)
        self.assertEqual(inventory.get_stock("SKU-1"), 3)

    def test_reserve_raises_when_insufficient_stock(self) -> None:
        inventory = InventoryService({"SKU-1": 1})
        with self.assertRaises(InsufficientStockError):
            inventory.reserve("SKU-1", 2)

    def test_restock_adds_units(self) -> None:
        inventory = InventoryService({"SKU-1": 1})
        inventory.restock("SKU-1", 4)
        self.assertEqual(inventory.get_stock("SKU-1"), 5)


if __name__ == "__main__":
    unittest.main()
