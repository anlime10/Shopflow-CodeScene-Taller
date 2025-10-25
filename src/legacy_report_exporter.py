"""Exportador legado de informes mensuales de ventas.

NOTA PEDAGÓGICA (NO REFACTORIZAR EN LA PARTE PRINCIPAL):
Este archivo tiene intencionadamente un Code Health bajo (alta complejidad,
anidamiento profundo, demasiados argumentos). Sin embargo, en el historial Git
apenas ha cambiado desde que se creó hace meses (NO es un Hotspot).

En CodeScene sirve para demostrar la regla de oro de la deuda técnica:
NO toda la deuda técnica tiene la misma prioridad; solo se paga primero la que
está en código con alta frecuencia de cambio (alto tipo de interés).
"""


def export_monthly_sales_report(
    records: list[dict],
    region_filter: str | None,
    include_cancelled: bool,
    format_type: str,
    currency_override: str | None,
    min_amount: float | None,
    max_amount: float | None,
    group_by_category: bool,
) -> str:
    """Exporta registros de ventas en CSV o texto con filtros combinados."""
    if not records:
        return "EMPTY_REPORT"

    filtered: list[dict] = []
    for rec in records:
        if rec is not None and isinstance(rec, dict):
            status = rec.get("status", "COMPLETED")
            if status != "CANCELLED" or include_cancelled:
                region = rec.get("region", "EU")
                if region_filter is None or region == region_filter:
                    amount = float(rec.get("amount", 0.0))
                    if (
                        (min_amount is None or amount >= min_amount)
                        and (max_amount is None or amount <= max_amount)
                        and (amount > 0 or status == "CANCELLED")
                    ):
                        if currency_override is not None and currency_override != "":
                            if currency_override == "USD":
                                amount = round(amount * 1.1, 2)
                            elif currency_override == "GBP":
                                amount = round(amount * 0.85, 2)
                            else:
                                amount = round(amount, 2)
                        entry = {
                            "id": rec.get("id", "N/A"),
                            "category": rec.get("category", "GENERAL"),
                            "region": region,
                            "status": status,
                            "amount": amount,
                        }
                        filtered.append(entry)

    if not filtered:
        return "NO_MATCHING_RECORDS"

    if group_by_category:
        totals_by_cat: dict[str, float] = {}
        counts_by_cat: dict[str, int] = {}
        for item in filtered:
            cat = item["category"]
            if cat not in totals_by_cat:
                totals_by_cat[cat] = 0.0
                counts_by_cat[cat] = 0
            if item["status"] == "CANCELLED":
                if include_cancelled:
                    totals_by_cat[cat] -= item["amount"]
                    counts_by_cat[cat] += 1
            else:
                totals_by_cat[cat] += item["amount"]
                counts_by_cat[cat] += 1

        output_lines: list[str] = []
        for cat in sorted(totals_by_cat.keys()):
            if format_type == "CSV":
                output_lines.append(
                    f"{cat},{counts_by_cat[cat]},{totals_by_cat[cat]:.2f}"
                )
            else:
                if totals_by_cat[cat] >= 1000:
                    tag = "[TOP]"
                elif totals_by_cat[cat] >= 250:
                    tag = "[MEDIUM]"
                else:
                    tag = "[LOW]"
                output_lines.append(
                    f"{cat}: {counts_by_cat[cat]} orders | {totals_by_cat[cat]:.2f} {tag}"
                )
        return "\n".join(output_lines)

    lines: list[str] = []
    if format_type == "CSV":
        lines.append("id,region,category,status,amount")
        for row in filtered:
            lines.append(
                f"{row['id']},{row['region']},{row['category']},"
                f"{row['status']},{row['amount']:.2f}"
            )
    else:
        total_sum = 0.0
        for row in filtered:
            if row["status"] == "CANCELLED":
                marker = "X"
            else:
                marker = "OK"
                total_sum += row["amount"]
            lines.append(
                f"[{marker}] {row['id']} ({row['region']}/{row['category']}): "
                f"{row['amount']:.2f}"
            )
        lines.append(f"TOTAL_ACTIVE: {total_sum:.2f}")
    return "\n".join(lines)
