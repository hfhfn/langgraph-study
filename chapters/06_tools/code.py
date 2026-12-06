import sys

sys.path.insert(0, ".")

from typing import TypedDict, Annotated, Literal
from operator import add

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, ToolMessage

from utils import get_llm
from tools import get_all_tools, print_tool_info


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]


def agent_node(state: AgentState) -> dict:
    """
    智能体节点：决定是否需要调用工具
    """
    llm = get_llm()
    tools = get_all_tools()
    llm_with_tools = llm.bind_tools(tools)

    response = llm_with_tools.invoke(state["messages"])

    return {"messages": [response]}


def should_use_tools(state: AgentState) -> Literal["tools", "end"]:
    """
    路由函数：判断是否需要调用工具
    """
    last_message = state["messages"][-1]

    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    return "end"


def build_graph():
    """
    构建带工具调用的图
    """
    tools = get_all_tools()
    tool_node = ToolNode(tools)

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node)

    workflow.add_edge(START, "agent")

    workflow.add_conditional_edges(
        "agent",
        should_use_tools,
        {
            "tools": "tools",
            "end": END,
        },
    )

    workflow.add_edge("tools", "agent")

    return workflow.compile()


def print_messages(messages: list[BaseMessage]):
    """
    格式化打印消息
    """
    for msg in messages:
        if isinstance(msg, HumanMessage):
            print(f"\n[用户]: {msg.content}")
        elif isinstance(msg, AIMessage):
            if msg.content:
                print(f"\n[AI]: {msg.content}")
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                for tc in msg.tool_calls:
                    print(f"\n[AI调用工具]: {tc['name']}({tc['args']})")
        elif isinstance(msg, ToolMessage):
            print(f"[工具结果]: {msg.content}")


def main():
    print_tool_info()

    graph = build_graph()

    print("\n" + "=" * 50)
    print("智能问答助手（工具版）- 输入 'quit' 退出")
    print("=" * 50)
    print("示例问题:")
    print("  - 现在几点了？")
    print("  - 计算 123 * 456")
    print("  - 帮我生成一个1到100的随机数")
    print("  - 这句话有多少个字：你好世界")
    print("  - 100公里等于多少英里")
    print("=" * 50)

    state: AgentState = {"messages": []}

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
        if isinstance(last_message, AIMessage) and last_message.content:
            print(f"\n[AI]: {last_message.content}")


if __name__ == "__main__":
    main()
