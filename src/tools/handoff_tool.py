from __future__ import annotations

import hashlib
from datetime import UTC, datetime
from typing import Any


def create_handoff_ticket(query: str, decision: dict[str, Any], user_id: str = "demo_user") -> dict[str, Any]:
    now = datetime.now(UTC)
    seed = f"{user_id}-{query}-{now.isoformat()}"
    ticket_id = "T" + hashlib.sha1(seed.encode("utf-8")).hexdigest()[:8].upper()
    return {
        "ticket_id": ticket_id,
        "user_id": user_id,
        "summary": query,
        "risk_reason": decision.get("reason", "low_confidence"),
        "created_at": now.isoformat(timespec="seconds"),
    }
