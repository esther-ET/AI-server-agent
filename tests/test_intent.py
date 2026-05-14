from src.nlu.intent import classify_intent


def test_refund_intent():
    assert classify_intent("超过7天还能退款吗")["intent"] == "refund"


def test_complaint_intent_priority():
    assert classify_intent("客服不处理我要投诉举报")["intent"] == "complaint"
