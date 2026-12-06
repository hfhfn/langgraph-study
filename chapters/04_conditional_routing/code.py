import sys

sys.path.insert(0, ".")

from typing import TypedDict, Annotated, Literal
from operator import add
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from utils import get_llm


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    question_type: str
    response: str


CLASSIFY_PROMPT = """判断以下问题的复杂程度，选择一个类别：

- simple: 简单问题，可以用1-2句话回答的事实性问题
- complex: 复杂问题，需要详细解释、分析或多步骤推理
- casual: 闲聊，日常对话、问候或玩笑

只返回类别名称，不要其他内容。

问题：{question}"""

SIMPLE_ANSWER_PROMPT = """请用1-2句话简洁回答用户的问题。
问题：{question}"""

COMPLEX_ANSWER_PROMPT = """请详细回答用户的问题，包括：
1. 核心概念解释
2. 相关背景信息
3. 具体示例（如果适用）

问题：{question}"""

CASUAL_ANSWER_PROMPT = """用户在进行日常对话，请友好、自然地回应。
用户说：{question}"""


def classify_node(state: AgentState) -> dict:
    """
    问题分类节点：判断问题类型
    """
    llm = get_llm(temperature=0)

    last_message = state["messages"][-1]
    question = last_message.content if isinstance(last_message, HumanMessage) else ""

    prompt = CLASSIFY_PROMPT.format(question=question)
    response = llm.invoke(prompt)

    question_type = response.content.strip().lower()

    if question_type not in ["simple", "complex", "casual"]:
        question_type = "simple"

    return {"question_type": question_type}


def simple_answer_node(state: AgentState) -> dict:
    """
    简单回答节点：快速回答简单问题
    """
    llm = get_llm()

    question = state["messages"][-1].content
    prompt = SIMPLE_ANSWER_PROMPT.format(question=question)

    response = llm.invoke(prompt)

    return {"messages": [response], "response": response.content}


def complex_answer_node(state: AgentState) -> dict:
    """
    复杂回答节点：详细分析复杂问题
    """
    llm = get_llm()

    question = state["messages"][-1].content
    prompt = COMPLEX_ANSWER_PROMPT.format(question=question)

    response = llm.invoke(prompt)

    return {"messages": [response], "response": response.content}


def casual_answer_node(state: AgentState) -> dict:
    """
    闲聊节点：友好回应日常对话
    """
    llm = get_llm()

    question = state["messages"][-1].content
    prompt = CASUAL_ANSWER_PROMPT.format(question=question)

    response = llm.invoke(prompt)

    return {"messages": [response], "response": response.content}


def route_by_type(
    state: AgentState,
) -> Literal["simple_answer", "complex_answer", "casual_answer"]:
    """
    路由函数：根据问题类型选择处理节点
    """
    question_type = state["question_type"]

    if question_type == "simple":
        return "simple_answer"
    elif question_type == "complex":
        return "complex_answer"
    else:
        return "casual_answer"


def build_graph():
    """
    构建条件路由图
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("classify", classify_node)
    workflow.add_node("simple_answer", simple_answer_node)
    workflow.add_node("complex_answer", complex_answer_node)
    workflow.add_node("casual_answer", casual_answer_node)

    workflow.add_edge(START, "classify")

    workflow.add_conditional_edges(
        "classify",
        route_by_type,
        {
            "simple_answer": "simple_answer",
            "complex_answer": "complex_answer",
            "casual_answer": "casual_answer",
        },
    )

    workflow.add_edge("simple_answer", END)
    workflow.add_edge("complex_answer", END)
    workflow.add_edge("casual_answer", END)

    return workflow.compile()


def main():
    graph = build_graph()

    print("=" * 50)
    print("智能问答助手（条件路由版）- 输入 'quit' 退出")
    print("=" * 50)
    print("提示：试试不同类型的问题")
    print("  - 简单问题：1+1等于几？")
    print("  - 复杂问题：请解释量子计算的原理")
    print("  - 闲聊：今天天气不错")
    print("=" * 50)

    state: AgentState = {"messages": [], "question_type": "", "response": ""}

    while True:
        user_input = input("\n[用户]: ").strip()

        if user_input.lower() == "quit":
            print("\n再见！")
            break

        if not user_input:
            continue

        state["messages"].append(HumanMessage(content=user_input))

        result = graph.invoke(state)

        state["messages"] = result["messages"]
        state["question_type"] = result["question_type"]
        state["response"] = result["response"]

        type_emoji = {"simple": "⚡", "complex": "🔍", "casual": "💬"}

        print(
            f"\n[{type_emoji.get(result['question_type'], '❓')} {result['question_type']}]"
        )
        print(f"[AI]: {result['response']}")


if __name__ == "__main__":
    main()
