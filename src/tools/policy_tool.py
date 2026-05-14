from __future__ import annotations

from typing import Any

from src.rag.retriever import KeywordRetriever


class PolicyTool:
    def __init__(self, policies: list[dict[str, Any]]):
        self.retriever = KeywordRetriever(policies)

    def search_policy(self, query: str, scene: str = "refund", top_k: int = 3) -> list[dict[str, Any]]:
        return self.retriever.search(query=query, scene=scene, top_k=top_k)
