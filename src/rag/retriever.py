from __future__ import annotations

import re
from typing import Any


TOKEN_PATTERN = re.compile(r"[\w\u4e00-\u9fff]+")


def tokenize(text: str) -> list[str]:
    raw_tokens = TOKEN_PATTERN.findall(text.lower())
    tokens: list[str] = []
    for token in raw_tokens:
        tokens.append(token)
        if len(token) >= 2 and re.search(r"[\u4e00-\u9fff]", token):
            tokens.extend(token[i : i + 2] for i in range(len(token) - 1))
    return tokens


def build_search_text(doc: dict[str, Any]) -> str:
    fields = [
        "title",
        "conditions",
        "answer",
        "exceptions",
        "tags",
        "name",
        "category",
        "target_users",
        "selling_points",
        "constraints",
        "template",
        "scene",
        "emotion",
        "intent",
    ]
    values: list[str] = []
    for field in fields:
        value = doc.get(field)
        if isinstance(value, list):
            values.extend(str(item) for item in value)
        elif value is not None:
            values.append(str(value))
    return " ".join(values)


def doc_id(doc: dict[str, Any]) -> str:
    return str(doc.get("id") or doc.get("product_id"))


class KeywordRetriever:
    def __init__(self, docs: list[dict[str, Any]]):
        self.docs = docs
        self.index = [(doc, tokenize(build_search_text(doc))) for doc in docs]

    def search(self, query: str, scene: str | None = None, top_k: int = 3) -> list[dict[str, Any]]:
        query_tokens = tokenize(query)
        query_set = set(query_tokens)
        results: list[dict[str, Any]] = []

        for doc, tokens in self.index:
            token_set = set(tokens)
            overlap = query_set & token_set
            if not overlap:
                continue

            score = len(overlap) / max(len(query_set), 1)
            if scene and doc.get("scene") == scene:
                score += 0.18
            if scene == "recommendation" and doc.get("product_id"):
                score += 0.12
            tags = doc.get("tags") or []
            tag_hits = [tag for tag in tags if str(tag).lower() in query.lower()]
            score += min(0.2, 0.05 * len(tag_hits))
            score += min(0.12, float(doc.get("priority", 0)) / 100)
            if doc.get("stock") == "out_of_stock":
                score -= 0.2

            item = dict(doc)
            item["_score"] = round(min(score, 1.0), 3)
            item["_matched_terms"] = sorted(overlap)[:12]
            item["_doc_id"] = doc_id(doc)
            results.append(item)

        results.sort(key=lambda row: row["_score"], reverse=True)
        return results[:top_k]
