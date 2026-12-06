import operator
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict


class State(TypedDict):
    total: Annotated[int, operator.add]


def node_a(state):
    print(f"  node_a 入参 total: {state['total']}")
    return {"total": 10}

def node_b(state):
    print(f"  node_b 入参 total: {state['total']}")
    return {"total": 20}

def node_c(state):
    print(f"  node_c 入参 total: {state['total']}")
    return {"total": 100}


graph = StateGraph(State)
graph.add_node(node_a)
graph.add_node(node_b)
graph.add_node(node_c)
graph.add_edge(START, "node_a")
graph.add_edge(START, "node_b")
graph.add_edge(["node_a", "node_b"], "node_c")
graph.add_edge("node_c", END)

app = graph.compile()
result = app.invoke({"total": 0})
print("最终结果:", result)
# 预期: node_a(+10) + node_b(+20) = 30 进入 node_c, node_c(+100) = 130