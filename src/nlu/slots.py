from __future__ import annotations

import re


def extract_slots(query: str, intent: str) -> dict[str, object]:
    slots: dict[str, object] = {}

    budget_match = re.search(r"(\d+)\s*元?(以内|以下|左右)?", query)
    if budget_match and intent == "recommendation":
        slots["budget"] = int(budget_match.group(1))

    if "超过7天" in query or "超过七天" in query or "8天" in query or "八天" in query:
        slots["time"] = "over_7_days"
    elif "7天" in query or "七天" in query:
        slots["time"] = "within_or_about_7_days"

    for category in ["蓝牙耳机", "耳机", "面霜", "双肩包", "礼物", "衣服"]:
        if category in query:
            slots["category"] = category
            break

    for status in ["已发货", "发货", "签收", "拒收"]:
        if status in query:
            slots["order_status"] = status
            break

    if "女朋友" in query:
        slots["target_user"] = "女朋友"
    if "敏感肌" in query:
        slots["skin_type"] = "敏感肌"
    if "通勤" in query:
        slots["use_case"] = "通勤"

    return slots
