"""
Annotated[list, func]: Annotated类型可以接收各种自定义逻辑的函数func
比如:
    return (left + right) * 2
    return right
    return left + right
使用场景: 聊天记录滑动窗口
    total = left + right
    return total[-2:]  # 这里逻辑可以作为聊天记录滑动窗口, 截取最后两个对话
"""

import operator
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict


def custom_add(left: list, right: list) -> list:
    print(f"  custom_add called: {left} + {right}")
    total = left + right
    return total[-2:]  # 这里逻辑可以作为聊天记录滑动窗口, 截取最后两个元素


class State1(TypedDict):
    results: Annotated[list, operator.add]

class State2(TypedDict):
    results: Annotated[list, custom_add]


def node_a(state):
    print("node_a executing")
    return {"results": ["a"]}

def node_b(state):
    print("node_b executing")
    return {"results": ["b"]}

def node_c(state):
    print(f"node_c executing, results so far: {state['results']}")
    return {"results": ["c"]}


def build_graph(state_class):
    graph = StateGraph(state_class)
    graph.add_node(node_a)
    graph.add_node(node_b)
    graph.add_node(node_c)
    graph.add_edge(START, "node_a")
    graph.add_edge(START, "node_b")
    graph.add_edge(["node_a", "node_b"], "node_c")
    graph.add_edge("node_c", END)
    return graph.compile()


print("===== operator.add =====")
app1 = build_graph(State1)
result1 = app1.invoke({"results": []})
print("result:", result1)

print("\n===== custom_add =====")
app2 = build_graph(State2)
result2 = app2.invoke({"results": []})
print("result:", result2)