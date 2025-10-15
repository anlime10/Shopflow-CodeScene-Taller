"""Tests unitarios para el exportador legado (código congelado)."""

import unittest

from src.legacy_report_exporter import export_monthly_sales_report


class TestLegacyReportExporter(unittest.TestCase):
    def setUp(self) -> None:
        self.records = [
            {"id": "S1", "region": "EU", "category": "BOOKS", "status": "COMPLETED", "amount": 100.0},
            {"id": "S2", "region": "EU", "category": "TECH", "status": "COMPLETED", "amount": 400.0},
            {"id": "S3", "region": "US", "category": "TECH", "status": "CANCELLED", "amount": 50.0},
        ]

    def test_empty_records(self) -> None:
        result = export_monthly_sales_report([], None, False, "TEXT", None, None, None, False)
        self.assertEqual(result, "EMPTY_REPORT")

    def test_csv_export_filtered_by_region(self) -> None:
        result = export_monthly_sales_report(
            self.records, "EU", False, "CSV", None, None, None, False
        )
        self.assertIn("id,region,category,status,amount", result)
        self.assertIn("S1,EU,BOOKS,COMPLETED,100.00", result)
        self.assertNotIn("S3", result)

    def test_grouped_text_export(self) -> None:
        result = export_monthly_sales_report(
            self.records, "EU", False, "TEXT", "USD", None, None, True
        )
        self.assertIn("BOOKS: 1 orders | 110.00 [LOW]", result)
        self.assertIn("TECH: 1 orders | 440.00 [MID]", result)


if __name__ == "__main__":
    unittest.main()
