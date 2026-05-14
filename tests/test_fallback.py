from src.agent.orchestrator import CustomerServiceAgent


def test_high_risk_complaint_fallback():
    agent = CustomerServiceAgent()
    result = agent.handle("我已经投诉三次了，再不给处理我就举报", history=[{"role": "user", "content": "投诉"}] * 3)
    assert result["fallback"]["should_fallback"] is True


def test_normal_refund_not_fallback():
    agent = CustomerServiceAgent()
    result = agent.handle("超过7天还能退款吗")
    assert result["fallback"]["should_fallback"] is False
