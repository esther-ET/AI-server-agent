from src.agent.orchestrator import CustomerServiceAgent


def test_retrieval_refund_over_7_days():
    agent = CustomerServiceAgent()
    result = agent.handle("签收8天了衣服还能退吗")
    ids = [doc["_doc_id"] for doc in result["retrieved_docs"]]
    assert "refund_over_7d" in ids


def test_retrieval_product_recommendation():
    agent = CustomerServiceAgent()
    result = agent.handle("200元以内通勤蓝牙耳机推荐")
    ids = [doc["_doc_id"] for doc in result["retrieved_docs"]]
    assert "p_earphone_001" in ids
