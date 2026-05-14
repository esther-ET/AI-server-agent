from __future__ import annotations

import json
from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = PROJECT_ROOT / "data"


def load_jsonl(path: str | Path) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    file_path = Path(path)
    with file_path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSONL at {file_path}:{line_no}: {exc}") from exc
    return rows


def load_kb() -> dict[str, list[dict[str, Any]]]:
    kb_dir = DATA_DIR / "kb"
    return {
        "policies": load_jsonl(kb_dir / "policies.jsonl"),
        "products": load_jsonl(kb_dir / "products.jsonl"),
        "scripts": load_jsonl(kb_dir / "scripts.jsonl"),
    }


def load_eval_dataset(name: str) -> list[dict[str, Any]]:
    return load_jsonl(DATA_DIR / "eval" / f"{name}.jsonl")
