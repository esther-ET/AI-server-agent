from __future__ import annotations

from collections import Counter
from typing import Any


REQUIRED_POLICY_FIELDS = {
    "id",
    "scene",
    "title",
    "conditions",
    "answer",
    "exceptions",
    "priority",
    "risk_level",
    "tags",
}
REQUIRED_PRODUCT_FIELDS = {
    "product_id",
    "name",
    "category",
    "price",
    "target_users",
    "selling_points",
    "constraints",
    "stock",
    "rating",
    "after_sales_risk",
    "tags",
}
REQUIRED_SCRIPT_FIELDS = {
    "id",
    "scene",
    "emotion",
    "intent",
    "template",
    "risk_level",
    "forbidden",
}

FORBIDDEN_MARKETING_WORDS = ("全网第一", "永久有效", "一定赔偿", "马上退款", "马上送到")


def _check_required(rows: list[dict[str, Any]], required: set[str], id_field: str) -> list[str]:
    errors: list[str] = []
    ids = [row.get(id_field) for row in rows]
    for duplicated_id, count in Counter(ids).items():
        if duplicated_id and count > 1:
            errors.append(f"Duplicate {id_field}: {duplicated_id}")

    for index, row in enumerate(rows, start=1):
        missing = sorted(required - set(row))
        if missing:
            errors.append(f"Row {index} missing fields: {missing}")
        for field in required:
            if field in row and row[field] in ("", [], None):
                errors.append(f"Row {index} has empty field: {field}")
    return errors


def validate_kb(kb: dict[str, list[dict[str, Any]]]) -> list[str]:
    errors: list[str] = []
    errors.extend(_check_required(kb["policies"], REQUIRED_POLICY_FIELDS, "id"))
    errors.extend(_check_required(kb["products"], REQUIRED_PRODUCT_FIELDS, "product_id"))
    errors.extend(_check_required(kb["scripts"], REQUIRED_SCRIPT_FIELDS, "id"))

    for product in kb["products"]:
        if not isinstance(product.get("price"), (int, float)):
            errors.append(f"Product {product.get('product_id')} price must be numeric")
        if not 0 <= float(product.get("rating", 0)) <= 5:
            errors.append(f"Product {product.get('product_id')} rating must be 0-5")
        text = f"{product.get('selling_points', '')} {product.get('constraints', '')}"
        for word in FORBIDDEN_MARKETING_WORDS:
            if word in text:
                errors.append(f"Product {product.get('product_id')} contains forbidden word: {word}")

    for policy in kb["policies"]:
        if policy.get("risk_level") == "high" and int(policy.get("priority", 0)) < 8:
            errors.append(f"High-risk policy {policy.get('id')} should have priority >= 8")

    for script in kb["scripts"]:
        for word in FORBIDDEN_MARKETING_WORDS:
            if word in script.get("template", ""):
                errors.append(f"Script {script.get('id')} contains forbidden word: {word}")

    return errors
