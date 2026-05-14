from __future__ import annotations

from typing import Any


HIGH_RISK_WORDS = ["举报", "监管", "曝光", "律师", "起诉", "赔偿", "赔我", "账号被盗", "扣钱", "支付异常"]


def decide_fallback(
    query: str,
    intent: str,
    emotion_result: dict[str, Any],
    confidence_detail: dict[str, float],
    history_turns: int,
    retrieved_docs: list[dict[str, Any]],
) -> dict[str, Any]:
    reasons: list[str] = []

    if any(word in query for word in HIGH_RISK_WORDS):
        reasons.append("命中高风险词")
    if not retrieved_docs and intent not in {"smalltalk", "unknown"}:
        reasons.append("知识库未召回有效证据")
    if emotion_result.get("emotion") == "angry" and history_turns >= 3:
        reasons.append("愤怒情绪且多轮未解决")
    if confidence_detail["confidence"] < 0.45:
        reasons.append("综合置信度低于阈值")
    if intent == "unknown":
        reasons.append("意图无法识别")

    should_fallback = bool(reasons)
    action = "human_handoff" if should_fallback else "ai_answer"
    return {
        "should_fallback": should_fallback,
        "action": action,
        "reason": "；".join(reasons) if reasons else "置信度满足自动回复条件",
    }
