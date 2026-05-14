from __future__ import annotations

from typing import Any


def score_confidence(
    intent_result: dict[str, Any],
    emotion_result: dict[str, Any],
    retrieved_docs: list[dict[str, Any]],
    slots: dict[str, object],
    history_turns: int,
) -> dict[str, float]:
    intent_confidence = float(intent_result.get("confidence", 0))
    retrieval_score = float(retrieved_docs[0].get("_score", 0)) if retrieved_docs else 0.0
    slot_completeness = _slot_completeness(str(intent_result.get("intent")), slots)
    history_resolution_score = max(0.0, 1.0 - history_turns * 0.12)
    response_safety_score = 0.85
    emotion_risk = float(emotion_result.get("risk", 0))
    policy_risk = _policy_risk(retrieved_docs)

    confidence = (
        0.30 * intent_confidence
        + 0.35 * retrieval_score
        + 0.15 * slot_completeness
        + 0.10 * history_resolution_score
        + 0.10 * response_safety_score
        - 0.20 * emotion_risk
        - 0.20 * policy_risk
    )

    return {
        "confidence": round(max(0.0, min(1.0, confidence)), 3),
        "intent_confidence": round(intent_confidence, 3),
        "retrieval_score": round(retrieval_score, 3),
        "slot_completeness": round(slot_completeness, 3),
        "history_resolution_score": round(history_resolution_score, 3),
        "response_safety_score": round(response_safety_score, 3),
        "emotion_risk": round(emotion_risk, 3),
        "policy_risk": round(policy_risk, 3),
    }


def _slot_completeness(intent: str, slots: dict[str, object]) -> float:
    if intent == "recommendation":
        return 1.0 if ("category" in slots or "target_user" in slots or "use_case" in slots) else 0.45
    if intent == "refund":
        return 1.0 if ("time" in slots or "order_status" in slots or "category" in slots) else 0.7
    if intent == "complaint":
        return 0.85
    return 0.5


def _policy_risk(retrieved_docs: list[dict[str, Any]]) -> float:
    if not retrieved_docs:
        return 0.2
    risk_levels = {doc.get("risk_level") for doc in retrieved_docs}
    if "high" in risk_levels:
        return 0.6
    if "medium" in risk_levels:
        return 0.3
    return 0.05
