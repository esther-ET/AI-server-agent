from __future__ import annotations

import json

import streamlit as st

from src.agent.orchestrator import CustomerServiceAgent
from src.data.loaders import load_kb
from src.data.validators import validate_kb
from src.eval.run_eval import run_all


st.set_page_config(page_title="电商 AI 客服 Agent", layout="wide")


@st.cache_resource
def get_agent() -> CustomerServiceAgent:
    return CustomerServiceAgent(load_kb())


agent = get_agent()

st.title("电商 AI 客服 Agent MVP")
st.caption("退款咨询、商品推荐、投诉处理 | RAG 检索 + 置信度 + 人工兜底 + 离线评测")

with st.sidebar:
    st.header("演示问题")
    examples = [
        "我买的衣服签收8天了还能退吗？",
        "200元以内通勤用的蓝牙耳机推荐一下",
        "你们物流太慢了，我已经投诉三次了，再不处理我就举报",
        "退款多久到账？",
        "敏感肌适合哪款面霜？",
    ]
    selected_example = st.radio("选择一条样例", examples, index=0)

    st.divider()
    st.header("知识库校验")
    errors = validate_kb(load_kb())
    if errors:
        st.error(f"发现 {len(errors)} 个问题")
        st.json(errors)
    else:
        st.success("知识库校验通过")

    st.divider()
    if st.button("运行离线评测"):
        st.session_state.eval_result = run_all()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

query = st.chat_input("输入用户问题，或直接使用左侧样例")

col_a, col_b = st.columns([1, 4])
with col_a:
    use_example = st.button("发送样例")
if use_example:
    query = selected_example

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    result = agent.handle(query, history=st.session_state.messages[:-1])
    st.session_state.messages.append({"role": "assistant", "content": result["answer"]})
    st.session_state.last_result = result
    st.rerun()

if "last_result" in st.session_state:
    result = st.session_state.last_result
    st.divider()
    st.subheader("Agent 决策过程")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("意图", result["intent"]["intent"], result["intent"]["confidence"])
    c2.metric("情绪", result["emotion"]["emotion"], result["emotion"]["risk"])
    c3.metric("综合置信度", result["confidence"]["confidence"])
    c4.metric("动作", result["fallback"]["action"])

    if result["fallback"]["should_fallback"]:
        st.warning(result["fallback"]["reason"])
        if result["ticket"]:
            st.info(f"人工工单：{result['ticket']['ticket_id']}")
    else:
        st.success(result["fallback"]["reason"])

    tab1, tab2, tab3, tab4 = st.tabs(["检索证据", "置信度明细", "Prompt", "原始 JSON"])
    with tab1:
        for doc in result["retrieved_docs"]:
            title = doc.get("title") or doc.get("name")
            st.markdown(f"**{doc['_doc_id']} | {title} | score={doc['_score']}**")
            st.json({k: v for k, v in doc.items() if not k.startswith("_")}, expanded=False)
    with tab2:
        st.json(result["confidence"])
        st.write("槽位：")
        st.json(result["slots"])
    with tab3:
        st.code(result["prompt"], language="text")
    with tab4:
        st.code(json.dumps(result, ensure_ascii=False, indent=2), language="json")

if "eval_result" in st.session_state:
    st.divider()
    st.subheader("离线评测结果")
    eval_result = st.session_state.eval_result
    m1, m2, m3, m4, m5 = st.columns(5)
    m1.metric("Intent Acc", eval_result["intent_accuracy"])
    m2.metric("Complaint Recall", eval_result["complaint_recall"])
    m3.metric("Recall@3", eval_result["retrieval_recall_at_3"])
    m4.metric("Fallback P/R", f"{eval_result['fallback_precision']}/{eval_result['fallback_recall']}")
    m5.metric("Unsafe", eval_result["unsafe_answer_count"])
    st.json(eval_result, expanded=False)
