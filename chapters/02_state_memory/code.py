import sys

sys.path.insert(0, ".")

from typing import TypedDict, Annotated
from operator import add
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from utils import get_llm


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]


def chat_node(state: AgentState) -> dict:
    """
    对话节点：基于历史消息生成回复
    """
    llm = get_llm()

    response = llm.invoke(state["messages"])

    return {"messages": [response]}


def build_graph():
    """
    构建支持多轮对话的图
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("chat", chat_node)

    workflow.add_edge(START, "chat")
    workflow.add_edge("chat", END)

    return workflow.compile()


def print_messages(messages: list[BaseMessage]):
    for msg in messages:
        if isinstance(msg, HumanMessage):
            print(f"[用户]: {msg.content}")
        elif isinstance(msg, AIMessage):
            print(f"[AI]: {msg.content}")


def main():
    graph = build_graph()

    state: AgentState = {"messages": []}

    print("=" * 50)
    print("智能问答助手 - 输入 'quit' 退出")
    print("=" * 50)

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

        last_message = result["messages"][-1]
        print(f"\n[AI]: {last_message.content}")


if __name__ == "__main__":
    main()
