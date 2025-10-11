"""Tests unitarios para reglas fiscales y formateo de facturas."""

import unittest

from src.invoice_formatter import format_invoice
from src.pricing_rules import calculate_tax, get_currency, get_tax_rate


class TestPricingAndInvoice(unittest.TestCase):
    def test_tax_rates_and_currencies(self) -> None:
        self.assertEqual(get_tax_rate("ES"), 0.21)
        self.assertEqual(get_tax_rate("US"), 0.08)
        self.assertEqual(get_currency("UK"), "GBP")
        self.assertEqual(calculate_tax(100.0, "DE"), 19.0)

    def test_format_invoice_spain_standard(self) -> None:
        invoice = format_invoice(
            {
                "order_id": "ORD-100",
                "customer_name": "Ana López",
                "country": "ES",
                "subtotal": 100.0,
                "discount": 10.0,
                "shipping_cost": 5.99,
                "tax": 20.16,
                "total": 116.15,
                "requires_manual_review": False,
            }
        )
        self.assertIn("FACTURA ORD-100", invoice)
        self.assertIn("IVA (21%): 20.16 €", invoice)
        self.assertNotIn("revisión manual", invoice)

    def test_format_invoice_with_manual_review_us(self) -> None:
        invoice = format_invoice(
            {
                "order_id": "ORD-200",
                "customer_name": "John Doe",
                "country": "US",
                "subtotal": 3500.0,
                "discount": 0.0,
                "shipping_cost": 32.99,
                "tax": 282.64,
                "total": 3815.63,
                "requires_manual_review": True,
            }
        )
        self.assertIn("Sales Tax (8%): 282.64 $", invoice)
        self.assertIn("revisión manual", invoice)


if __name__ == "__main__":
    unittest.main()
