from __future__ import annotations

from typing import Any

from src.rag.ranker import rank_products
from src.rag.retriever import KeywordRetriever


class ProductTool:
    def __init__(self, products: list[dict[str, Any]]):
        self.retriever = KeywordRetriever(products)

    def search_product(self, query: str, slots: dict[str, object], top_k: int = 3) -> list[dict[str, Any]]:
        candidates = self.retriever.search(query=query, scene="recommendation", top_k=top_k * 2)
        return rank_products(candidates, slots)[:top_k]
