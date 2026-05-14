from __future__ import annotations

from typing import Any


def rank_products(candidates: list[dict[str, Any]], slots: dict[str, object]) -> list[dict[str, Any]]:
    budget = slots.get("budget")
    ranked: list[dict[str, Any]] = []
    for item in candidates:
        score = float(item.get("_score", 0))
        price = float(item.get("price", 0))
        rating = float(item.get("rating", 0))

        score += rating / 5 * 0.15
        if item.get("stock") == "in_stock":
            score += 0.1
        if budget and price <= float(budget):
            score += 0.2
        if item.get("after_sales_risk") == "medium":
            score -= 0.05
        elif item.get("after_sales_risk") == "high":
            score -= 0.12

        row = dict(item)
        row["_score"] = round(min(score, 1.0), 3)
        ranked.append(row)
    return sorted(ranked, key=lambda row: row["_score"], reverse=True)
