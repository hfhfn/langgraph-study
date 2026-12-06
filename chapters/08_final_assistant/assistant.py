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
    question: str
    intent: str
    answer: str
    quality_score: int
    retry_count: int
    tool_call_count: int
    error: str


SYSTEM_PROMPT = """你是一个智能问答助手，具有以下能力：

1. 回答各类知识问题
2. 使用工具执行特定任务（计算、查询时间、生成随机数、单位转换、统计字数）
3. 进行深度分析和解释

回答原则：
- 准确：确保信息正确
- 清晰：表达简洁明了
- 有帮助：给出实用建议
- 友好：保持礼貌和耐心

如果需要使用工具，请直接调用。如果问题超出你的能力范围，请诚实说明。"""

INTENT_PROMPT = """分析用户问题的意图，选择最匹配的类别：

1. tool_task - 需要使用工具的任务（计算、查询时间、随机数、单位转换、字数统计）
2. knowledge_qa - 知识问答（事实、概念、解释）
3. complex_analysis - 需要深度分析的问题（多步骤推理、对比分析、详细解释）
4. casual_chat - 日常对话、问候

只返回类别名称，不要解释。

用户问题：{question}
对话历史：
{history}"""

QUALITY_CHECK_PROMPT = """评估以下回答的质量。

问题：{question}
回答：{answer}

评分标准（1-10分）：
- 是否直接回答了问题
- 回答是否准确、完整
- 表达是否清晰

只返回一个数字（1-10），不要其他内容。"""


def classify_intent(state: AgentState) -> dict:
    """
    意图分类节点
    """
    llm = get_llm(temperature=0)

    last_message = state["messages"][-1]
    question = last_message.content if isinstance(last_message, HumanMessage) else ""

    history = "\n".join(
        [
            f"{'用户' if isinstance(m, HumanMessage) else 'AI'}: {m.content}"
            for m in state["messages"][-4:]
            if m.content
        ]
    )

    prompt = INTENT_PROMPT.format(question=question, history=history)
    response = llm.invoke(prompt)

    intent = response.content.strip().lower()

    valid_intents = ["tool_task", "knowledge_qa", "complex_analysis", "casual_chat"]
    if intent not in valid_intents:
        intent = "knowledge_qa"

    return {"intent": intent}


def route_by_intent(
    state: AgentState,
) -> Literal["knowledge_qa", "tool_agent", "complex_analysis", "casual_chat"]:
    """
    根据意图路由
    """
    intent_map = {
        "tool_task": "tool_agent",
        "knowledge_qa": "knowledge_qa",
        "complex_analysis": "complex_analysis",
        "casual_chat": "casual_chat",
    }
    return intent_map.get(state["intent"], "knowledge_qa")


def knowledge_qa_node(state: AgentState) -> dict:
    """
    知识问答节点
    """
    llm = get_llm()

    messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(state["messages"])
    response = llm.invoke(messages)

    return {"messages": [response], "answer": response.content}


def tool_agent_node(state: AgentState) -> dict:
    """
    工具智能体节点
    """
    llm = get_llm()

    messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(state["messages"])

    if state["tool_call_count"] >= 5:
        # 达到工具调用上限：不再绑定工具，强制模型给出最终回答
        response = llm.invoke(messages)
    else:
        llm_with_tools = llm.bind_tools(get_all_tools())
        response = llm_with_tools.invoke(messages)

    return {"messages": [response]}


def tool_executor_node(state: AgentState) -> dict:
    """
    工具执行节点
    """
    tools = get_all_tools()
    tool_node = ToolNode(tools)

    result = tool_node.invoke(state)

    tool_count = state["tool_call_count"]
    last_message = state["messages"][-1]
    if hasattr(last_message, "tool_calls"):
        tool_count += len(last_message.tool_calls)

    return {"messages": result["messages"], "tool_call_count": tool_count}


def check_more_tools(state: AgentState) -> Literal["tools", "finalize"]:
    """
    检查是否需要继续调用工具
    """
    last_message = state["messages"][-1]

    # 只要还有未执行的 tool_calls 就必须执行，否则消息序列非法；
    # 调用次数上限由 tool_agent_node 通过「不再绑定工具」来实现。
    if hasattr(last_message, "tool_calls") and last_message.tool_calls:
        return "tools"

    return "finalize"


def finalize_tool_answer(state: AgentState) -> dict:
    """
    整合工具结果生成最终回答
    """
    llm = get_llm()

    messages = list(state["messages"])

    finalize_prompt = HumanMessage(
        content="请根据以上工具调用结果，给用户一个清晰的总结回答。"
    )
    messages.append(finalize_prompt)

    response = llm.invoke(messages)

    return {"messages": [response], "answer": response.content}


def complex_analysis_node(state: AgentState) -> dict:
    """
    深度分析节点
    """
    llm = get_llm()

    analysis_prompt = """请对以下问题进行深度分析，包括：
1. 问题背景和相关概念
2. 核心要点分析
3. 具体解释或示例
4. 总结

问题：{question}"""

    last_message = state["messages"][-1]
    question = last_message.content if isinstance(last_message, HumanMessage) else ""

    prompt = analysis_prompt.format(question=question)
    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)]

    response = llm.invoke(messages)

    return {"messages": [response], "answer": response.content}


def casual_chat_node(state: AgentState) -> dict:
    """
    闲聊节点
    """
    llm = get_llm()

    chat_prompt = """用户正在进行日常对话，请友好、自然地回应。
保持回答简短、亲切。

对话：{message}"""

    last_message = state["messages"][-1]
    message = last_message.content if isinstance(last_message, HumanMessage) else ""

    prompt = chat_prompt.format(message=message)
    messages = [SystemMessage(content=SYSTEM_PROMPT), HumanMessage(content=prompt)]

    response = llm.invoke(messages)

    return {"messages": [response], "answer": response.content}


def quality_check_node(state: AgentState) -> dict:
    """
    质量检查节点
    """
    llm = get_llm(temperature=0)

    # 优先使用本轮用户问题，避免把重试提示/工具总结提示误当成问题
    question = state.get("question", "")
    if not question:
        for msg in reversed(state["messages"]):
            if isinstance(msg, HumanMessage):
                question = msg.content
                break

    answer = state.get("answer", "")

    if not question or not answer:
        return {"quality_score": 7}

    prompt = QUALITY_CHECK_PROMPT.format(question=question, answer=answer)

    try:
        response = llm.invoke(prompt)
        score_str = "".join(filter(str.isdigit, response.content))
        score = int(score_str) if score_str else 7
        score = max(1, min(10, score))
    except Exception:
        score = 7

    return {"quality_score": score}


def should_retry(state: AgentState) -> Literal["retry", "end"]:
    """
    判断是否需要重试
    """
    if state["quality_score"] >= 6:
        return "end"

    if state["retry_count"] >= 2:
        return "end"

    return "retry"


def retry_node(state: AgentState) -> dict:
    """
    重试节点：增加计数并添加改进提示
    """
    new_count = state["retry_count"] + 1

    feedback = HumanMessage(
        content="上一个回答质量不够好，请改进你的回答，使其更加准确、完整、清晰。"
    )

    # 重置工具调用计数，让本轮重试可以重新使用工具
    return {
        "retry_count": new_count,
        "tool_call_count": 0,
        "messages": [feedback],
    }


def build_graph():
    """
    构建完整的智能问答助手图
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("classify_intent", classify_intent)
    workflow.add_node("knowledge_qa", knowledge_qa_node)
    workflow.add_node("tool_agent", tool_agent_node)
    workflow.add_node("tool_executor", tool_executor_node)
    workflow.add_node("finalize_tool_answer", finalize_tool_answer)
    workflow.add_node("complex_analysis", complex_analysis_node)
    workflow.add_node("casual_chat", casual_chat_node)
    workflow.add_node("quality_check", quality_check_node)
    workflow.add_node("retry", retry_node)

    workflow.add_edge(START, "classify_intent")

    workflow.add_conditional_edges(
        "classify_intent",
        route_by_intent,
        {
            "knowledge_qa": "knowledge_qa",
            "tool_agent": "tool_agent",
            "complex_analysis": "complex_analysis",
            "casual_chat": "casual_chat",
        },
    )

    workflow.add_conditional_edges(
        "tool_agent",
        check_more_tools,
        {
            "tools": "tool_executor",
            "finalize": "finalize_tool_answer",
        },
    )

    workflow.add_edge("tool_executor", "tool_agent")
    workflow.add_edge("finalize_tool_answer", "quality_check")

    workflow.add_edge("knowledge_qa", "quality_check")
    workflow.add_edge("complex_analysis", "quality_check")
    workflow.add_edge("casual_chat", "quality_check")

    workflow.add_conditional_edges(
        "quality_check",
        should_retry,
        {
            "retry": "retry",
            "end": END,
        },
    )

    # 重试时按原始意图重新走对应分支（例如工具任务仍可继续调用工具）
    workflow.add_conditional_edges(
        "retry",
        route_by_intent,
        {
            "knowledge_qa": "knowledge_qa",
            "tool_agent": "tool_agent",
            "complex_analysis": "complex_analysis",
            "casual_chat": "casual_chat",
        },
    )

    return workflow.compile()


class SmartAssistant:
    """
    智能问答助手封装类
    """

    def __init__(self):
        self.graph = build_graph()
        self.state: AgentState = {
            "messages": [],
            "question": "",
            "intent": "",
            "answer": "",
            "quality_score": 0,
            "retry_count": 0,
            "tool_call_count": 0,
            "error": "",
        }

    def chat(self, user_input: str) -> str:
        """
        进行对话
        """
        self.state["question"] = user_input
        self.state["messages"].append(HumanMessage(content=user_input))
        self.state["retry_count"] = 0
        self.state["tool_call_count"] = 0

        try:
            result = self.graph.invoke(self.state)

            self.state["messages"] = result["messages"]
            self.state["intent"] = result.get("intent", "")
            self.state["answer"] = result.get("answer", "")
            self.state["quality_score"] = result.get("quality_score", 0)
            self.state["retry_count"] = result.get("retry_count", 0)
            self.state["tool_call_count"] = result.get("tool_call_count", 0)

            return self.state["answer"]

        except Exception as e:
            error_msg = f"抱歉，处理您的请求时出现错误：{str(e)}"
            self.state["error"] = str(e)
            return error_msg

    def clear_history(self):
        """
        清除对话历史
        """
        self.state = {
            "messages": [],
            "question": "",
            "intent": "",
            "answer": "",
            "quality_score": 0,
            "retry_count": 0,
            "tool_call_count": 0,
            "error": "",
        }

    def get_history(self) -> list:
        """
        获取对话历史
        """
        return self.state["messages"]


def main():
    assistant = SmartAssistant()

    print("=" * 60)
    print("🤖 智能问答助手 v1.0")
    print("=" * 60)
    print("我可以帮你：")
    print("  📚 回答知识问题")
    print("  🔧 执行工具任务（计算、时间、随机数、单位转换、字数统计）")
    print("  💡 深度分析复杂问题")
    print("  💬 进行日常对话")
    print("-" * 60)
    print("命令：quit(退出) | clear(清除历史) | history(历史) | help(帮助)")
    print("=" * 60)

    while True:
        try:
            user_input = input("\n👤 你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n再见！👋")
            break

        if not user_input:
            continue

        if user_input.lower() in ["quit", "exit", "q"]:
            print("\n🤖 再见！👋")
            break

        if user_input.lower() == "clear":
            assistant.clear_history()
            print("\n🤖 对话历史已清除。")
            continue

        if user_input.lower() == "history":
            messages = assistant.get_history()
            print("\n📜 对话历史:")
            for msg in messages:
                if isinstance(msg, HumanMessage):
                    print(f"  👤 {msg.content}")
                elif isinstance(msg, AIMessage) and msg.content:
                    print(f"  🤖 {msg.content[:100]}...")
            continue

        if user_input.lower() == "help":
            print("\n📖 帮助:")
            print("  - 直接输入问题，我会尽力回答")
            print("  - 可以进行多轮对话，我会记住上下文")
            print("  - clear: 清除对话历史")
            print("  - history: 查看对话历史")
            print("  - quit/exit: 退出程序")
            continue

        print("\n🤖 思考中...", end="", flush=True)

        response = assistant.chat(user_input)

        print("\r" + " " * 20 + "\r", end="")

        intent_emoji = {
            "tool_task": "🔧",
            "knowledge_qa": "📚",
            "complex_analysis": "💡",
            "casual_chat": "💬",
        }
        emoji = intent_emoji.get(assistant.state["intent"], "🤖")

        print(f"\n{emoji} AI: {response}")

        if assistant.state.get("tool_call_count", 0) > 0:
            print(f"   [使用了 {assistant.state['tool_call_count']} 个工具]")

        if assistant.state.get("quality_score", 0) < 6:
            print(f"   [回答质量: {assistant.state['quality_score']}/10]")


if __name__ == "__main__":
    main()
