import sys

sys.path.insert(0, ".")

from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from utils import get_llm


class AgentState(TypedDict):
    question: str
    answer: str


def answer_node(state: AgentState) -> dict:
    """
    回答节点：调用LLM回答问题
    """
    llm = get_llm()
    question = state["question"]

    response = llm.invoke(question)

    return {"answer": response.content}


def build_graph():
    """
    构建最简单的LangGraph图
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("answer", answer_node)

    workflow.add_edge(START, "answer")
    workflow.add_edge("answer", END)

    return workflow.compile()


def main():
    graph = build_graph()

    result = graph.invoke({"question": "什么是LangGraph？用一句话回答。"})

    print("=" * 50)
    print(f"问题: {result['question']}")
    print(f"回答: {result['answer']}")
    print("=" * 50)


if __name__ == "__main__":
    main()
