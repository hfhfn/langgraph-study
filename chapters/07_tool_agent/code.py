import sys

sys.path.insert(0, ".")

from typing import TypedDict, Annotated, Literal
from operator import add

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage

from utils import get_llm

sys.path.insert(0, "chapters/06_tools")
from tools import get_all_tools


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    tool_call_count: int


SYSTEM_PROMPT = """你是一个智能问答助手，可以使用工具来帮助回答问题。

当你收到用户的问题时：
1. 分析问题是否需要使用工具
2. 如果需要，选择合适的工具并调用
3. 可以连续调用多个工具
4. 基于工具结果或直接回答用户

可用工具：
- calculator: 数学计算
- get_current_time: 获取当前时间
- generate_random_number: 生成随机数
- word_count: 统计字数
- unit_converter: 单位转换

注意：你最多可以调用5次工具，请合理安排工具使用。"""


def agent_node(state: AgentState) -> dict:
    """
    智能体节点：分析问题并决定行动
    """
    llm = get_llm()

    messages = state["messages"]

    if not any(isinstance(m, SystemMessage) for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)

    if state["tool_call_count"] >= 5:
        # 达到工具调用上限：不再绑定工具，强制模型给出最终回答
        response = llm.invoke(messages)
    else:
        llm_with_tools = llm.bind_tools(get_all_tools())
        response = llm_with_tools.invoke(messages)

    return {"messages": [response]}


def should_continue(state: AgentState) -> Literal["tools", "end"]:
    """
    路由函数：决定是调用工具还是结束
    """
    last_message = state["messages"][-1]

    # 只要还有未执行的 tool_calls 就必须进入 tools 节点，
    # 否则消息序列里会留下没有 ToolMessage 应答的 tool_calls，后续调用会报错。
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    return "end"


def tool_count_node(state: AgentState) -> dict:
    """
    统计本轮对话（最后一条用户消息之后）的工具调用次数
    """
    count = 0
    for msg in reversed(state["messages"]):
        if isinstance(msg, HumanMessage):
            break
        if isinstance(msg, AIMessage) and getattr(msg, "tool_calls", None):
            count += len(msg.tool_calls)

    return {"tool_call_count": count}


def build_graph():
    """
    构建工具智能体图
    """
    tools = get_all_tools()
    tool_node = ToolNode(tools)

    workflow = StateGraph(AgentState)

    workflow.add_node("agent", agent_node)
    workflow.add_node("tools", tool_node)
    workflow.add_node("count_tools", tool_count_node)

    workflow.add_edge(START, "agent")

    workflow.add_conditional_edges(
        "agent",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        },
    )

    workflow.add_edge("tools", "count_tools")
    workflow.add_edge("count_tools", "agent")

    return workflow.compile()


def format_conversation(messages: list[BaseMessage]) -> str:
    """
    格式化对话历史
    """
    output = []
    for msg in messages:
        if isinstance(msg, SystemMessage):
            continue
        elif isinstance(msg, HumanMessage):
            output.append(f"👤 用户: {msg.content}")
        elif isinstance(msg, AIMessage):
            if msg.content:
                output.append(f"🤖 AI: {msg.content}")
            if hasattr(msg, "tool_calls") and msg.tool_calls:
                for tc in msg.tool_calls:
                    args_str = ", ".join(f"{k}={v}" for k, v in tc["args"].items())
                    output.append(f"🔧 调用工具: {tc['name']}({args_str})")
        elif hasattr(msg, "name") and hasattr(msg, "content"):
            output.append(f"⚡ {msg.name}: {msg.content}")

    return "\n".join(output)


def main():
    graph = build_graph()

    print("=" * 60)
    print("智能问答助手（工具智能体版）- 输入 'quit' 退出")
    print("=" * 60)
    print("示例问题:")
    print("  - 现在几点了？")
    print("  - 帮我计算 (123 + 456) * 2")
    print("  - 生成一个1-100的随机数，然后乘以2")
    print("  - 100公里等于多少英里？现在是几点？")
    print("  - 统计这句话的字数：你好世界")
    print("=" * 60)

    state: AgentState = {"messages": [], "tool_call_count": 0}

    while True:
        user_input = input("\n👤 你: ").strip()

        if user_input.lower() == "quit":
            print("\n再见！👋")
            break

        if not user_input:
            continue

        state["messages"].append(HumanMessage(content=user_input))
        state["tool_call_count"] = 0

        result = graph.invoke(state)

        state["messages"] = result["messages"]
        state["tool_call_count"] = result["tool_call_count"]

        print("\n" + "-" * 60)

        last_ai_content = None
        for msg in reversed(result["messages"]):
            if isinstance(msg, AIMessage) and msg.content:
                last_ai_content = msg.content
                break

        if last_ai_content:
            print(f"🤖 AI: {last_ai_content}")
        else:
            print("🤖 AI: [已执行工具操作]")

        if result["tool_call_count"] > 0:
            print(f"\n📊 本次共调用 {result['tool_call_count']} 次工具")

        print("-" * 60)


if __name__ == "__main__":
    main()
