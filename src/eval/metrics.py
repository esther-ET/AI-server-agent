from __future__ import annotations


def accuracy(pairs: list[tuple[object, object]]) -> float:
    if not pairs:
        return 0.0
    return sum(1 for actual, expected in pairs if actual == expected) / len(pairs)


def recall_at_k(retrieved: list[str], expected: list[str], k: int) -> float:
    if not expected:
        return 1.0
    top_k = set(retrieved[:k])
    return 1.0 if top_k & set(expected) else 0.0


def precision_recall_binary(predictions: list[bool], labels: list[bool]) -> dict[str, float]:
    tp = sum(1 for pred, label in zip(predictions, labels) if pred and label)
    fp = sum(1 for pred, label in zip(predictions, labels) if pred and not label)
    fn = sum(1 for pred, label in zip(predictions, labels) if not pred and label)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {"precision": round(precision, 3), "recall": round(recall, 3)}
