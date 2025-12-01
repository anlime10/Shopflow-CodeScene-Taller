"""Tests unitarios de regresión para src/order_processor.py.

Esta suite es tu red de seguridad durante todo el taller.
Ejecútala tras cada cambio con:
    python3 -m unittest discover -s tests -v
"""

import unittest

from src.inventory import InsufficientStockError, InventoryService
from src.models import OrderItem, OrderRequest
from src.order_processor import estimate_order_quote, process_order


def _build_default_inventory() -> InventoryService:
    return InventoryService(
        {
            "LAPTOP-1": 10,
            "MOUSE-1": 50,
            "BOOK-1": 30,
            "MONITOR-1": 20,
        }
    )


class TestOrderProcessor(unittest.TestCase):
    """Cubre las reglas de negocio clave de process_order y estimate_order_quote."""

    def _run_process_order(
        self,
        request: OrderRequest,
        inventory: InventoryService,
    ) -> dict:
        """Helper centralizado para facilitar el Paso 3 del taller.

        Cuando en el Paso 3 cambies la firma de process_order para aceptar
        un OrderRequest, solo tendrás que cambiar el cuerpo de este método a:
            return process_order(request, inventory)
        """
        return process_order(
            order_id=request.order_id,
            customer_name=request.customer_name,
            customer_tier=request.customer_tier,
            customer_country=request.customer_country,
            items=request.items,
            inventory=inventory,
            coupon_code=request.coupon_code,
            shipping_method=request.shipping_method,
            is_gift=request.is_gift,
            gift_message=request.gift_message,
            express_insurance=request.express_insurance,
            loyalty_points_used=request.loyalty_points_used,
        )

    def _run_estimate_quote(self, request: OrderRequest) -> dict:
        """Helper centralizado para facilitar los Pasos 3 y 4 del taller.

        Cuando cambies la firma de estimate_order_quote para aceptar
        un OrderRequest, solo tendrás que cambiar este método a:
            return estimate_order_quote(request)
        """
        return estimate_order_quote(
            customer_tier=request.customer_tier,
            customer_country=request.customer_country,
            items=request.items,
            coupon_code=request.coupon_code,
            shipping_method=request.shipping_method,
            is_gift=request.is_gift,
            express_insurance=request.express_insurance,
        )

    def test_standard_domestic_order_basic_flow(self) -> None:
        inventory = _build_default_inventory()
        request = OrderRequest(
            order_id="ORD-001",
            customer_name="Laura Gómez",
            customer_tier="STANDARD",
            customer_country="ES",
            items=[OrderItem("BOOK-1", "Clean Code", "BOOKS", 40.0, 2, 0.6)],
        )
        result = self._run_process_order(request, inventory)

        self.assertEqual(result["subtotal"], 80.0)
        self.assertEqual(result["discount"], 0.0)
        self.assertEqual(result["shipping_cost"], 5.99)
        self.assertEqual(result["tax"], 18.06)
        self.assertEqual(result["total"], 104.05)
        self.assertEqual(inventory.get_stock("BOOK-1"), 28)

    def test_vip_electronics_bulk_and_coupon_discount(self) -> None:
        inventory = _build_default_inventory()
        request = OrderRequest(
            order_id="ORD-002",
            customer_name="Carlos Ruiz",
            customer_tier="VIP",
            customer_country="ES",
            items=[OrderItem("LAPTOP-1", "Ultrabook", "ELECTRONICS", 600.0, 1, 1.8)],
            coupon_code="VIP30",
        )
        result = self._run_process_order(request, inventory)

        # 8% electronics (48) + 12% VIP (72) + VIP30 (30) = 150.0
        self.assertEqual(result["discount"], 150.0)
        self.assertEqual(result["shipping_cost"], 0.0)
        self.assertEqual(result["earned_points"], 90)
        self.assertEqual(result["total"], 544.5)

    def test_discount_cap_at_forty_percent(self) -> None:
        inventory = _build_default_inventory()
        request = OrderRequest(
            order_id="ORD-003",
            customer_name="Elena Martín",
            customer_tier="VIP",
            customer_country="ES",
            items=[OrderItem("LAPTOP-1", "Workstation", "ELECTRONICS", 500.0, 1, 2.0)],
            coupon_code="SUMMER20",
        )
        result = self._run_process_order(request, inventory)

        # 8% + 12% + 20% = 40% (200.0), dentro del límite o al tope exacto
        self.assertEqual(result["discount"], 200.0)

    def test_coupon_below_minimum_triggers_warning(self) -> None:
        inventory = _build_default_inventory()
        request = OrderRequest(
            order_id="ORD-003B",
            customer_name="Elena Martín",
            customer_tier="STANDARD",
            customer_country="ES",
            items=[OrderItem("MOUSE-1", "Ratón", "ACCESSORIES", 20.0, 1, 0.2)],
            coupon_code="WELCOME10",
        )
        result = self._run_process_order(request, inventory)

        self.assertEqual(result["discount"], 0.0)
        self.assertIn("Cupón WELCOME10 requiere un mínimo de 50.00.", result["warnings"])

    def test_pickup_and_freeship_coupon(self) -> None:
        inventory = _build_default_inventory()
        pickup_req = OrderRequest(
            order_id="ORD-003C",
            customer_name="Luis Torres",
            customer_tier="STANDARD",
            customer_country="ES",
            items=[OrderItem("BOOK-1", "Clean Architecture", "BOOKS", 35.0, 1, 0.5)],
            shipping_method="PICKUP",
            express_insurance=True,
        )
        pickup_result = self._run_process_order(pickup_req, inventory)
        self.assertEqual(pickup_result["shipping_cost"], 0.0)

        freeship_req = OrderRequest(
            order_id="ORD-003D",
            customer_name="Luis Torres",
            customer_tier="STANDARD",
            customer_country="US",
            items=[OrderItem("BOOK-1", "Clean Architecture", "BOOKS", 35.0, 1, 0.5)],
            coupon_code="FREESHIP",
        )
        freeship_result = self._run_process_order(freeship_req, inventory)
        self.assertEqual(freeship_result["shipping_cost"], 0.0)

    def test_express_international_shipping_insurance_and_gift(self) -> None:
        inventory = _build_default_inventory()
        request = OrderRequest(
            order_id="ORD-004",
            customer_name="Mike Ross",
            customer_tier="GOLD",
            customer_country="US",
            items=[OrderItem("MONITOR-1", "Monitor", "ELECTRONICS", 250.0, 2, 4.0)],
            shipping_method="EXPRESS",
            is_gift=True,
            gift_message="x" * 130,
            express_insurance=True,
        )
        result = self._run_process_order(request, inventory)

        # Gift desactiva descuento por tier GOLD; solo 8% electrónica sobre 500 = 40.0
        self.assertEqual(result["discount"], 40.0)
        # Express base 14.99 + US 18 + exceso peso (8-5)*2.5=7.5 -> 40.49
        # Seguro: max(3.5, round(460 * 0.015, 2)=6.9) = 6.9; Regalo: 4.5 -> 51.89
        self.assertEqual(result["shipping_cost"], 51.89)
        self.assertEqual(len(result["gift_message"]), 120)
        self.assertIn("Mensaje de regalo recortado a 120 caracteres.", result["warnings"])

    def test_loyalty_points_redemption_and_cap(self) -> None:
        inventory = _build_default_inventory()
        request = OrderRequest(
            order_id="ORD-005",
            customer_name="Sofía Díaz",
            customer_tier="SILVER",
            customer_country="ES",
            items=[OrderItem("BOOK-1", "Refactoring", "BOOKS", 50.0, 4, 0.5)],
            loyalty_points_used=5000,
        )
        result = self._run_process_order(request, inventory)

        self.assertTrue(result["points_discount"] > 0)
        self.assertIn("Canje de puntos limitado al 20% del total.", result["warnings"])

    def test_manual_fraud_review_triggered_for_high_value_standard_order(self) -> None:
        inventory = _build_default_inventory()
        request = OrderRequest(
            order_id="ORD-006",
            customer_name="Nuevo Cliente",
            customer_tier="STANDARD",
            customer_country="ES",
            items=[OrderItem("LAPTOP-1", "Pro Laptop", "ELECTRONICS", 800.0, 2, 2.0)],
        )
        result = self._run_process_order(request, inventory)

        self.assertTrue(result["requires_manual_review"])
        self.assertIn("Pedido marcado para revisión manual antifraude.", result["warnings"])

    def test_validation_and_stock_errors(self) -> None:
        inventory = _build_default_inventory()
        empty_req = OrderRequest("ORD-007", "Ana", "STANDARD", "ES", items=[])
        with self.assertRaises(ValueError):
            self._run_process_order(empty_req, inventory)

        no_stock_req = OrderRequest(
            "ORD-008",
            "Ana",
            "STANDARD",
            "ES",
            items=[OrderItem("LAPTOP-1", "Ultrabook", "ELECTRONICS", 600.0, 99, 1.5)],
        )
        with self.assertRaises(InsufficientStockError):
            self._run_process_order(no_stock_req, inventory)

    def test_estimate_order_quote_matches_process_order_pricing(self) -> None:
        inventory = _build_default_inventory()
        request = OrderRequest(
            order_id="ORD-009",
            customer_name="Pedro Sánchez",
            customer_tier="GOLD",
            customer_country="FR",
            items=[
                OrderItem("MOUSE-1", "Ratón Pro", "ELECTRONICS", 80.0, 3, 0.3),
                OrderItem("BOOK-1", "DDD", "BOOKS", 45.0, 1, 0.7),
            ],
            coupon_code="WELCOME10",
            shipping_method="STANDARD",
        )
        quote = self._run_estimate_quote(request)
        processed = self._run_process_order(request, inventory)

        self.assertEqual(quote["subtotal"], processed["subtotal"])
        self.assertEqual(quote["discount"], processed["discount"])
        self.assertEqual(quote["shipping_cost"], processed["shipping_cost"])
        self.assertEqual(quote["tax"], processed["tax"])
        self.assertEqual(quote["total"], processed["total"])


if __name__ == "__main__":
    unittest.main()
