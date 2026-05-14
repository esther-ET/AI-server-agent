from __future__ import annotations


INTENT_KEYWORDS = {
    "complaint": ["投诉", "举报", "太差", "生气", "气人", "赔", "客服不理", "不处理", "曝光", "监管"],
    "refund": ["退款", "退货", "退", "售后", "7天", "七天", "到账", "拒收", "发货"],
    "recommendation": ["推荐", "哪个好", "适合", "买", "礼物", "预算", "以内", "耳机", "面霜", "双肩包"],
    "logistics": ["物流", "快递", "配送", "送达", "签收"],
    "smalltalk": ["你好", "在吗", "谢谢", "hi", "hello"],
}


def classify_intent(query: str) -> dict[str, object]:
    text = query.lower()
    scores: dict[str, float] = {}
    matched: dict[str, list[str]] = {}

    for intent, keywords in INTENT_KEYWORDS.items():
        hits = [kw for kw in keywords if kw.lower() in text]
        if hits:
            matched[intent] = hits
            scores[intent] = min(1.0, 0.35 + 0.18 * len(hits))

    if "投诉" in query or "举报" in query or "赔" in query:
        scores["complaint"] = max(scores.get("complaint", 0), 0.88)

    if scores:
        intent = max(scores, key=scores.get)
        confidence = scores[intent]
    else:
        intent = "unknown"
        confidence = 0.2

    return {
        "intent": intent,
        "confidence": round(confidence, 3),
        "matched_keywords": matched.get(intent, []),
        "all_scores": scores,
    }
