# 电商 AI 客服 Agent MVP

一个面向面试演示的电商 AI 客服 Agent MVP，覆盖退款咨询、商品推荐、投诉处理三类场景。项目重点不是前端壳子，而是完整的 Agent 闭环：意图识别、情绪识别、知识库检索、Prompt 生成、置信度计算、人工兜底和离线评测。

## 快速开始

```bash
cd /Users/esther_et/code/ai_sever
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
or 
```bash
cd /Users/esther_et/code/ai_sever
.venv/bin/streamlit run app.py --server.port 8501 --server.address 127.0.0.1
```

## 运行评测

```bash
cd /Users/esther_et/code/ai_sever
python -m src.eval.run_eval
```

## 项目结构

```text
data/kb/        规则、商品、话术知识库
data/eval/      意图、检索、回复、兜底评测集
src/agent/      Agent 编排、置信度、兜底、Prompt
src/nlu/        意图、情绪、槽位抽取
src/rag/        关键词检索与排序
src/tools/      Function Calling 风格工具封装
src/eval/       离线评测脚本
app.py          Streamlit 交互 Demo
```

## 演示问题

- `我买的衣服签收8天了还能退吗？`
- `200元以内通勤用的蓝牙耳机推荐一下`
- `你们物流太慢了，我已经投诉三次了，再不处理我就举报`
