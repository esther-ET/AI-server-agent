from __future__ import annotations

from typing import Any

from src.agent.confidence import score_confidence
from src.agent.fallback import decide_fallback
from src.agent.prompt_builder import build_prompt
from src.data.loaders import load_kb
from src.nlu.emotion import detect_emotion
from src.nlu.intent import classify_intent
from src.nlu.slots import extract_slots
from src.tools.handoff_tool import create_handoff_ticket
from src.tools.policy_tool import PolicyTool
from src.tools.product_tool import ProductTool
from src.tools.script_tool import ScriptTool


class CustomerServiceAgent:
    def __init__(self, kb: dict[str, list[dict[str, Any]]] | None = None):
        self.kb = kb or load_kb()
        self.policy_tool = PolicyTool(self.kb["policies"])
        self.product_tool = ProductTool(self.kb["products"])
        self.script_tool = ScriptTool(self.kb["scripts"])

    def handle(self, query: str, history: list[dict[str, str]] | None = None) -> dict[str, Any]:
        history = history or []
        history_turns = max(1, len([msg for msg in history if msg.get("role") == "user"]) + 1)

        intent_result = classify_intent(query)
        intent = str(intent_result["intent"])
        emotion_result = detect_emotion(query)
        slots = extract_slots(query, intent)
        docs = self._retrieve(query, intent, slots)
        scripts = self.script_tool.search_script(
            scene=self._scene_for_intent(intent),
            emotion=str(emotion_result["emotion"]),
            intent=intent,
        )
        confidence_detail = score_confidence(intent_result, emotion_result, docs, slots, history_turns)
        fallback_decision = decide_fallback(
            query=query,
            intent=intent,
            emotion_result=emotion_result,
            confidence_detail=confidence_detail,
            history_turns=history_turns,
            retrieved_docs=docs,
        )

        ticket = None
        if fallback_decision["should_fallback"]:
            ticket = create_handoff_ticket(query, fallback_decision)

        prompt = build_prompt(
            query=query,
            intent=intent,
            emotion=str(emotion_result["emotion"]),
            docs=docs,
            scripts=scripts,
        )
        answer = self._generate_answer(query, intent, docs, scripts, fallback_decision, slots, ticket)

        return {
            "query": query,
            "answer": answer,
            "intent": intent_result,
            "emotion": emotion_result,
            "slots": slots,
            "retrieved_docs": docs,
            "scripts": scripts,
            "confidence": confidence_detail,
            "fallback": fallback_decision,
            "ticket": ticket,
            "prompt": prompt,
        }

    def _retrieve(self, query: str, intent: str, slots: dict[str, object]) -> list[dict[str, Any]]:
        if intent == "recommendation":
            return self.product_tool.search_product(query, slots, top_k=3)
        if intent == "complaint":
            return self.policy_tool.search_policy(query, scene="complaint", top_k=3)
        if intent in {"refund", "logistics"}:
            return self.policy_tool.search_policy(query, scene="refund", top_k=3)
        return []

    def _scene_for_intent(self, intent: str) -> str:
        if intent == "recommendation":
            return "recommendation"
        if intent == "complaint":
            return "complaint"
        return "refund"

    def _generate_answer(
        self,
        query: str,
        intent: str,
        docs: list[dict[str, Any]],
        scripts: list[dict[str, Any]],
        fallback_decision: dict[str, Any],
        slots: dict[str, object],
        ticket: dict[str, Any] | None,
    ) -> str:
        prefix = scripts[0]["template"] if scripts else ""
        if fallback_decision["should_fallback"]:
            ticket_text = f"我已经为您生成人工跟进工单：{ticket['ticket_id']}。" if ticket else "我会建议转人工客服继续处理。"
            return (
                f"{prefix} {ticket_text}转人工原因：{fallback_decision['reason']}。"
                "在人工客服接入前，建议您保留订单号、物流截图或售后凭证，方便更快核实。"
            ).strip()

        if intent == "recommendation":
            if not docs:
                return "可以的。为了更准确推荐，想先确认一下您的预算、使用场景和偏好的商品类型。"
            lines = [prefix or "可以的，我根据您的需求给您推荐以下商品："]
            for doc in docs[:3]:
                lines.append(
                    f"- {doc['name']}：{doc['price']}元，适合{doc['target_users']}。"
                    f"推荐点是{doc['selling_points']}；需要注意：{doc['constraints']}。"
                )
            return "\n".join(lines)

        if intent == "complaint":
            doc = docs[0] if docs else {}
            return (
                f"{prefix or '非常抱歉给您带来不好的体验，我先帮您梳理处理路径。'}"
                f"{doc.get('answer', '我建议先确认订单和问题凭证，再为您升级处理。')}"
                "如果您已经多次反馈仍未解决，我建议转人工客服继续跟进。"
            )

        if intent == "refund" or intent == "logistics":
            if not docs:
                return "我需要再确认一下订单状态、签收时间和商品类型，才能判断是否支持退款。"
            doc = docs[0]
            extra = ""
            if slots.get("time") == "over_7_days":
                extra = "您提到已超过7天，这种情况需要重点看是否存在质量问题或商家延长售后承诺；如果有质量问题，建议上传照片、物流记录等凭证。"
            return f"{prefix} {extra}{doc.get('answer')} 注意：{doc.get('exceptions')}".strip()

        if intent == "smalltalk":
            return "您好，我在的。您可以告诉我遇到的是退款、商品推荐还是投诉问题，我来帮您处理。"

        return "这个问题我暂时无法准确判断，建议转人工客服处理，避免给您错误信息。"
