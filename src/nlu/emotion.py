from __future__ import annotations


ANGRY_WORDS = ["投诉", "举报", "太差", "气死", "垃圾", "赔", "曝光", "再不", "必须"]
NEGATIVE_WORDS = ["慢", "不满", "不好", "失望", "坏了", "不处理", "等很久", "着急"]


def detect_emotion(query: str) -> dict[str, object]:
    angry_hits = [word for word in ANGRY_WORDS if word in query]
    negative_hits = [word for word in NEGATIVE_WORDS if word in query]

    if angry_hits:
        emotion = "angry"
        risk = min(1.0, 0.55 + 0.12 * len(angry_hits) + 0.05 * len(negative_hits))
    elif negative_hits:
        emotion = "negative"
        risk = min(0.75, 0.3 + 0.1 * len(negative_hits))
    else:
        emotion = "neutral"
        risk = 0.05

    return {
        "emotion": emotion,
        "risk": round(risk, 3),
        "matched_words": angry_hits + negative_hits,
    }
