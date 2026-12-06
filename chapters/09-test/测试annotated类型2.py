"""
# todo: 测试方式2, 并行节点 采用普通的list,
#  会报错:At key 'results': Can receive only one value per step. Use an Annotated key to handle multiple values.
"""

import operator
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict


# 方式1: Annotated[list, operator.add]
class State1(TypedDict):
    results: Annotated[list, operator.add]

# 方式2: 直接用 list，节点内部 append
class State2(TypedDict):
    results: list


def node_a_add(state):
    print("node_a executing")
    return {"results": ["a"]}

def node_b_add(state):
    print("node_b executing")
    return {"results": ["b"]}

def node_c_add(state):
    print(f"node_c executing, results so far: {state['results']}")
    return {"results": ["c"]}


def node_a_append(state):
    print("node_a executing")
    state["results"].append("a")
    return {"results": state["results"]}

def node_b_append(state):
    print("node_b executing")
    state["results"].append("b")
    return {"results": state["results"]}

def node_c_append(state):
    print(f"node_c executing, results so far: {state['results']}")
    state["results"].append("c")
    return {"results": state["results"]}


def build_graph(state_class, a, b, c):
    graph = StateGraph(state_class)
    graph.add_node("node_a", a)
    graph.add_node("node_b", b)
    graph.add_node("node_c", c)
    graph.add_edge(START, "node_a")
    graph.add_edge(START, "node_b")
    graph.add_edge(["node_a", "node_b"], "node_c")
    graph.add_edge("node_c", END)
    return graph.compile()


print("===== 方式1: Annotated[list, operator.add] =====")
app1 = build_graph(State1, node_a_add, node_b_add, node_c_add)
result1 = app1.invoke({"results": []})
print("result:", result1)

# todo: 测试方式2, 并行节点 采用普通的list,
#  会报错:At key 'results': Can receive only one value per step. Use an Annotated key to handle multiple values.
# print("\n===== 方式2: 直接 list + append =====")
# app2 = build_graph(State2, node_a_append, node_b_append, node_c_append)
# result2 = app2.invoke({"results": []})
# print("result:", result2)