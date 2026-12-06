import sys
import re

sys.path.insert(0, ".")

from typing import TypedDict, Annotated, Literal
from operator import add
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from utils import get_llm


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    question: str
    answer: str
    quality_score: int
    retry_count: int
    quality_feedback: str

GENERATE_PROMPT = """请回答以下问题，给出清晰、准确、有帮助的回答。

问题：{question}

{feedback}

直接给出回答，不要有前缀说明。"""

QUALITY_CHECK_PROMPT = """请评估以下回答的质量。

问题：{question}
回答：{answer}

评估标准：
- 准确性：回答是否准确回答了问题
- 完整性：回答是否完整覆盖了问题的要点
- 清晰度：回答是否清晰易懂

请给出1-10分的质量评分，并简要说明评分理由。

格式：
分数：X
理由：..."""


def generate_answer_node(state: AgentState) -> dict:
    """
    生成回答节点：根据问题和反馈生成回答
    """
    llm = get_llm()

    feedback = ""
    if state.get("quality_feedback") and state["retry_count"] > 0:
        feedback = f"上次回答的反馈：{state['quality_feedback']}\n请改进你的回答。"

    prompt = GENERATE_PROMPT.format(question=state["question"], feedback=feedback)

    response = llm.invoke(prompt)

    return {
        "answer": response.content,
        "messages": [AIMessage(content=response.content)],
    }


def quality_check_node(state: AgentState) -> dict:
    """
    质量检查节点：评估回答质量
    """
    llm = get_llm(temperature=0)

    prompt = QUALITY_CHECK_PROMPT.format(
        question=state["question"], answer=state["answer"]
    )

    response = llm.invoke(prompt)
    content = response.content

    try:
        score_line = [line for line in content.split("\n") if "分数" in line][0]
        # 只取第一个数字，避免 "7/10" 被拼成 710
        score_match = re.search(r"\d+", score_line)
        score = int(score_match.group()) if score_match else 5
        score = max(1, min(10, score))
    except (IndexError, ValueError):
        score = 5

    feedback_lines = [line for line in content.split("\n") if "理由" in line]
    feedback = (
        feedback_lines[0].replace("理由：", "").replace("理由:", "").strip()
        if feedback_lines
        else "无法解析反馈"
    )

    return {
        "quality_score": score,
        "quality_feedback": feedback,
    }


def should_retry(state: AgentState) -> Literal["retry", "end"]:
    """
    路由函数：决定是否重试
    """
    if state["quality_score"] >= 7:
        return "end"

    if state["retry_count"] >= 3:
        return "end"

    return "retry"


def increment_retry_node(state: AgentState) -> dict:
    """
    辅助节点：增加重试计数
    """
    return {"retry_count": state["retry_count"] + 1}


def build_graph():
    """
    构建带循环的质量检查图
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("generate_answer", generate_answer_node)
    workflow.add_node("quality_check", quality_check_node)
    workflow.add_node("increment_retry", increment_retry_node)

    workflow.add_edge(START, "generate_answer")
    workflow.add_edge("generate_answer", "quality_check")

    workflow.add_conditional_edges(
        "quality_check",
        should_retry,
        {
            "retry": "increment_retry",
            "end": END,
        },
    )

    workflow.add_edge("increment_retry", "generate_answer")

    return workflow.compile()


def main():
    graph = build_graph()

    print("=" * 50)
    print("智能问答助手（质量检查版）- 输入 'quit' 退出")
    print("=" * 50)

    while True:
        user_input = input("\n[用户]: ").strip()

        if user_input.lower() == "quit":
            print("\n再见！")
            break

        if not user_input:
            continue

        initial_state: AgentState = {
            "messages": [HumanMessage(content=user_input)],
            "question": user_input,
            "answer": "",
            "quality_score": 0,
            "retry_count": 0,
            "quality_feedback": "",
        }

        print("\n🔄 正在处理...")

        result = graph.invoke(initial_state)

        print(f"\n{'=' * 50}")
        print(f"📝 问题: {result['question']}")
        print(f"{'=' * 50}")
        print(f"🎯 质量分数: {result['quality_score']}/10")
        print(f"🔁 重试次数: {result['retry_count']}")
        if result["retry_count"] > 0:
            print(f"💡 改进反馈: {result['quality_feedback']}")
        print(f"{'=' * 50}")
        print(f"🤖 回答:\n{result['answer']}")
        print(f"{'=' * 50}")


if __name__ == "__main__":
    main()
