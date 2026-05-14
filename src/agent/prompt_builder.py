from __future__ import annotations

from typing import Any


SYSTEM_PROMPT = """你是电商平台 AI 客服助手。
你必须基于提供的知识库内容回答，不能编造政策、价格、库存、赔偿承诺。
当用户情绪消极时，先表达理解和歉意，再给出处理路径。
当信息不足时，先追问关键问题。
当置信度低、用户强烈不满、涉及投诉升级或高风险问题时，建议转人工客服。
回答要自然、简洁、可执行。"""


def build_prompt(
    query: str,
    intent: str,
    emotion: str,
    docs: list[dict[str, Any]],
    scripts: list[dict[str, Any]],
) -> str:
    evidence = "\n".join(_format_doc(doc) for doc in docs) or "无可用知识库证据"
    script_text = "\n".join(script.get("template", "") for script in scripts) or "无专用话术"
    return f"""{SYSTEM_PROMPT}

用户问题：{query}
识别意图：{intent}
用户情绪：{emotion}

可用知识库证据：
{evidence}

可参考话术：
{script_text}

请生成客服回复。"""


def _format_doc(doc: dict[str, Any]) -> str:
    if doc.get("product_id"):
        return (
            f"- [{doc['product_id']}] {doc['name']}，价格{doc['price']}元，"
            f"适合：{doc['target_users']}，卖点：{doc['selling_points']}，限制：{doc['constraints']}"
        )
    return (
        f"- [{doc.get('id')}] {doc.get('title')}: 条件：{doc.get('conditions')}；"
        f"答案：{doc.get('answer')}；例外：{doc.get('exceptions')}"
    )
