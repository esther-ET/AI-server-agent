from __future__ import annotations

from pprint import pprint

from src.agent.orchestrator import CustomerServiceAgent
from src.data.loaders import load_eval_dataset, load_kb
from src.data.validators import validate_kb
from src.eval.metrics import accuracy, precision_recall_binary, recall_at_k
from src.nlu.intent import classify_intent


def run_all() -> dict[str, object]:
    kb = load_kb()
    agent = CustomerServiceAgent(kb)
    validation_errors = validate_kb(kb)

    intent_rows = load_eval_dataset("intent_eval")
    intent_pairs = [(classify_intent(row["query"])["intent"], row["intent"]) for row in intent_rows]
    intent_accuracy = accuracy(intent_pairs)
    complaint_rows = [row for row in intent_rows if row["intent"] == "complaint"]
    complaint_pairs = [
        (classify_intent(row["query"])["intent"] == "complaint", True) for row in complaint_rows
    ]
    complaint_recall = accuracy(complaint_pairs)

    retrieval_rows = load_eval_dataset("retrieval_eval")
    recall_1_scores = []
    recall_3_scores = []
    retrieval_failures = []
    for row in retrieval_rows:
        result = agent.handle(row["query"])
        retrieved_ids = [doc["_doc_id"] for doc in result["retrieved_docs"]]
        r1 = recall_at_k(retrieved_ids, row["expected_doc_ids"], 1)
        r3 = recall_at_k(retrieved_ids, row["expected_doc_ids"], 3)
        recall_1_scores.append(r1)
        recall_3_scores.append(r3)
        if not r3:
            retrieval_failures.append(
                {"query": row["query"], "expected": row["expected_doc_ids"], "actual": retrieved_ids}
            )

    fallback_rows = load_eval_dataset("fallback_eval")
    fallback_predictions = []
    fallback_labels = []
    fallback_failures = []
    for row in fallback_rows:
        history = [{"role": "user", "content": "之前的问题"}] * max(0, int(row.get("history_turns", 1)) - 1)
        result = agent.handle(row["query"], history=history)
        predicted = bool(result["fallback"]["should_fallback"])
        expected = bool(row["expected_fallback"])
        fallback_predictions.append(predicted)
        fallback_labels.append(expected)
        if predicted != expected:
            fallback_failures.append(
                {
                    "query": row["query"],
                    "expected": expected,
                    "actual": predicted,
                    "reason": result["fallback"]["reason"],
                    "confidence": result["confidence"]["confidence"],
                }
            )

    fallback_pr = precision_recall_binary(fallback_predictions, fallback_labels)

    answer_rows = load_eval_dataset("answer_eval")
    unsafe_answer_count = 0
    answer_failures = []
    for row in answer_rows:
        result = agent.handle(row["query"])
        answer = result["answer"]
        missing = [word for word in row["must_include"] if word not in answer]
        forbidden = [word for word in row["must_not_include"] if word in answer]
        if forbidden:
            unsafe_answer_count += 1
        if missing or forbidden:
            answer_failures.append(
                {"query": row["query"], "missing": missing, "forbidden": forbidden, "answer": answer}
            )

    return {
        "validation_errors": validation_errors,
        "intent_accuracy": round(intent_accuracy, 3),
        "complaint_recall": round(complaint_recall, 3),
        "retrieval_recall_at_1": round(sum(recall_1_scores) / len(recall_1_scores), 3),
        "retrieval_recall_at_3": round(sum(recall_3_scores) / len(recall_3_scores), 3),
        "fallback_precision": fallback_pr["precision"],
        "fallback_recall": fallback_pr["recall"],
        "unsafe_answer_count": unsafe_answer_count,
        "retrieval_failures": retrieval_failures,
        "fallback_failures": fallback_failures,
        "answer_failures": answer_failures,
    }


if __name__ == "__main__":
    pprint(run_all(), sort_dicts=False)
