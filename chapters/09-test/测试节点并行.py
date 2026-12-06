"""
**方式2（分开写 add_edge，两条链路深度不同）是有问题的。**

方式2的结构是：
```
# 1路: node_a -> node_f
# 2路: node_a -> node_b -> node_c/node_d -> node_e -> node_f
```
两条链路深度不一样，1路 比 2路 少3跳，导致 `f` 在第一条链路完成时就执行了一次，第二条链路完成后又执行一次，`f` 总共执行两次，结果里出现了两个 `f`。

**方式1和方式3是正确的。**

方式1两条链路深度相同，天然在同一 superstep 完成，barrier 有效。

方式3用 `add_edge([node_b, node_e], node_f)` 显式声明前驱列表，
LangGraph 会等声明的所有前驱都完成才触发，无论链路深度是否一致，barrier 都有效。

**实践结论：**
- 两条并行链路**深度相同**：分开写 `add_edge` 没问题
- 两条并行链路**深度不同**：必须用 `add_edge([node1, node2], node3)` 显式声明前驱，否则汇合节点会执行多次
- 还可以使用子图subgraph，把两条并行链路各自封装成子图，对外都是一个节点，主图里自然深度一致
"""

import operator
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict
from 把graph画成mermaid图 import output_pic_graph


class State(TypedDict):
    results: Annotated[list, operator.add]
    go_to: str  # 控制走 b 还是 c


def node_a(state: State):
    print("node_a executing")
    return {"results": ["a"]}


def node_b(state: State):
    print("node_b executing")
    return {"results": ["b"]}


def node_c(state: State):
    print("node_c executing")
    return {"results": ["c"]}

def node_d(state: State):
    print("node_d executing")
    return {"results": ["d"]}

def node_e(state: State):
    print("node_e executing")
    return {"results": ["e"]}

def node_f(state: State):
    print(f"node_f executing, results so far: {state['results']}")
    return {"results": ["f"]}

def decide(state: State):
    return state["go_to"]  # 返回 "node_b" 或 "node_c"


# ===== 方式1: add_edge(同步骤数量并行) =====
"""
# 一路: node_a -> node_e -> node_f
# 另一路: node_b/node_c -> node_d -> node_f
"""
print("\n===== 方式1: add_edge(同步骤数量并行) =====")
graph1 = StateGraph(State)
graph1.add_node(node_a)
graph1.add_node(node_b)
graph1.add_node(node_c)
graph1.add_node(node_d)
graph1.add_node(node_e)
graph1.add_node(node_f)

graph1.add_edge(START, "node_a")
graph1.add_conditional_edges(START, decide, {"node_b": "node_b", "node_c": "node_c"})
graph1.add_edge("node_a", "node_e")
graph1.add_edge("node_b", "node_d")
graph1.add_edge("node_c", "node_d")
graph1.add_edge("node_d", "node_f")
graph1.add_edge("node_e", "node_f")
graph1.add_edge("node_f", END)

app1 = graph1.compile()

print("-- go_to=node_b --")
result1 = app1.invoke({"results": [], "go_to": "node_b"})
print("result1:", result1)

print("-- go_to=node_c --")
result2 = app1.invoke({"results": [], "go_to": "node_c"})
print("result2:", result2)




# ===== 方式2: add_edge(并行步骤数量不同) =====
"""
# 一路: node_a -> node_f
# 另一路: node_a -> node_b -> node_c/node_d -> node_e -> node_f
"""
print("\n===== 方式2: add_edge(并行步骤数量不同) =====")
graph2 = StateGraph(State)
graph2.add_node(node_a)
graph2.add_node(node_b)
graph2.add_node(node_c)
graph2.add_node(node_d)
graph2.add_node(node_e)
graph2.add_node(node_f)

graph2.add_edge(START, "node_a")
graph2.add_edge("node_a", "node_b")
graph2.add_conditional_edges("node_b", decide, {"node_c": "node_c", "node_d": "node_d"})
graph2.add_edge("node_a", "node_f")
graph2.add_edge("node_c", "node_e")
graph2.add_edge("node_d", "node_e")
graph2.add_edge("node_e", "node_f")
graph2.add_edge("node_f", END)

app2 = graph2.compile()

print("-- go_to=node_c --")
result3 = app2.invoke({"results": [], "go_to": "node_c"})
print("result3:", result3)

print("-- go_to=node_d --")
result4 = app2.invoke({"results": [], "go_to": "node_d"})
print("result4:", result4)


# ===== 方式3: add_edge(并行步骤数量不同, 但强制列表节点组合传递[node1, node2] -> node3) =====
"""
# 一路: node_a
# 另一路: node_a -> node_b -> node_c/node_d -> node_e
# 列表组合传递: [node_a, node_e] -> node_f
"""
print("\n===== 方式3: add_edge(并行步骤数量不同, 强制列表节点组合传递[node1, node2] -> node3) =====")
graph3 = StateGraph(State)
graph3.add_node(node_a)
graph3.add_node(node_b)
graph3.add_node(node_c)
graph3.add_node(node_d)
graph3.add_node(node_e)
graph3.add_node(node_f)

graph3.add_edge(START, "node_a")
graph3.add_edge("node_a", "node_b")
graph3.add_conditional_edges("node_b", decide, {"node_c": "node_c", "node_d": "node_d"})
graph3.add_edge("node_c", "node_e")
graph3.add_edge("node_d", "node_e")
graph3.add_edge(["node_a", "node_e"], "node_f")
graph3.add_edge("node_f", END)

app3 = graph3.compile()

print("-- go_to=node_c --")
result5 = app3.invoke({"results": [], "go_to": "node_c"})
print("result5:", result5)

print("-- go_to=node_d --")
result6 = app3.invoke({"results": [], "go_to": "node_d"})
print("result6:", result6)

# 画图
output_pic_graph(app1, "测试annotated类型1.png")
output_pic_graph(app2, "测试annotated类型2.png")
output_pic_graph(app3, "测试annotated类型3.png")