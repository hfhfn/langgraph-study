import sys

sys.path.insert(0, ".")

from typing import TypedDict, Annotated
from operator import add
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage, SystemMessage
from utils import get_llm


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    intent: str
    formatted_answer: str


INTENT_PROMPT = """分析用户问题的意图类型，从以下选项中选择一个：
- 知识问答：用户在询问某个知识点或概念
- 任务请求：用户希望AI帮助完成某个任务 
- 闲聊：用户在进行日常对话
- 其他：不属于以上类型

只返回类型名称，不要其他解释。

用户问题：{question}"""

ANSWER_PROMPT = """你是一个智能问答助手。

用户意图：{intent}
对话历史：
{history}

请根据用户意图和历史对话，回答用户的问题。回答要简洁、准确。"""


def analyze_intent_node(state: AgentState) -> dict:
    """
    意图识别节点：分析用户问题的类型
    """
    llm = get_llm(temperature=0)

    last_message = state["messages"][-1]
    question = last_message.content if isinstance(last_message, HumanMessage) else ""

    prompt = INTENT_PROMPT.format(question=question)
    response = llm.invoke(prompt)

    intent = response.content.strip()

    return {"intent": intent}


def generate_answer_node(state: AgentState) -> dict:
    """
    生成回答节点：基于意图和历史对话生成回答
    """
    llm = get_llm()

    history = "\n".join(
        [
            f"{'用户' if isinstance(m, HumanMessage) else 'AI'}: {m.content}"
            for m in state["messages"]
        ]
    )

    prompt = ANSWER_PROMPT.format(intent=state["intent"], history=history)

    response = llm.invoke(prompt)

    return {"messages": [response]}


def format_output_node(state: AgentState) -> dict:
    """
    格式化输出节点：美化输出格式
    """
    last_ai_message = None
    for msg in reversed(state["messages"]):
        if isinstance(msg, AIMessage):
            last_ai_message = msg.content
            break

    formatted = f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
📝 意图识别: {state['intent']}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🤖 回答:
{last_ai_message}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━"""

    return {"formatted_answer": formatted}


def build_graph():
    """
    构建三阶段顺序处理图
    """
    workflow = StateGraph(AgentState)

    workflow.add_node("analyze_intent", analyze_intent_node)
    workflow.add_node("generate_answer", generate_answer_node)
    workflow.add_node("format_output", format_output_node)

    workflow.add_edge(START, "analyze_intent")
    workflow.add_edge("analyze_intent", "generate_answer")
    workflow.add_edge("generate_answer", "format_output")
    workflow.add_edge("format_output", END)

    return workflow.compile()


def main():
    graph = build_graph()

    state: AgentState = {"messages": [], "intent": "", "formatted_answer": ""}

    state["messages"].append(
        SystemMessage(content="你是一个智能问答助手，擅长识别用户意图并给出准确回答。")
    )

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
        state["intent"] = result["intent"]
        state["formatted_answer"] = result["formatted_answer"]

        print(result["formatted_answer"])


if __name__ == "__main__":
    main()
