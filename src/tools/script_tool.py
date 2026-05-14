from __future__ import annotations

from typing import Any

from src.rag.retriever import KeywordRetriever


class ScriptTool:
    def __init__(self, scripts: list[dict[str, Any]]):
        self.scripts = [script for script in scripts if not script.get("forbidden")]
        self.retriever = KeywordRetriever(self.scripts)

    def search_script(self, scene: str, emotion: str, intent: str, top_k: int = 2) -> list[dict[str, Any]]:
        query = f"{scene} {emotion} {intent}"
        results = self.retriever.search(query=query, scene=scene, top_k=top_k)
        if results:
            return results
        return [
            script
            for script in self.scripts
            if script.get("scene") == scene and script.get("intent") == intent
        ][:top_k]
