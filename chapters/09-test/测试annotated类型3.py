"""
结论非常清晰：

**方式2的问题暴露得很彻底。**

`node_a` 和 `node_b` 拿到的是**同一个对象**（id 相同：`1501646707456`），所以 `node_a` 修改后，`node_b` 入参已经是 `['a']` 了，`node_b` 再追加变成 `['a', 'b']`。两个节点互相污染了同一份数据。

然后 `operator.add` reducer 把 `node_a` 返回的 `['a', 'b']`、`node_b` 返回的 `['a', 'b']`、原始 state `['a', 'b']` 三份全加在一起，进入 `node_c` 时已经是 `['a', 'b', 'a', 'b', 'a', 'b']`，最终结果彻底乱掉。

**核心结论：**

- 并行节点拿到的是**同一个 state 对象的引用**，不是各自独立的副本
- 直接修改 state 会造成节点间数据污染，结果不可预期
- 正确做法是**只返回新增的部分**，让框架的 reducer 负责合并，节点内部不触碰旧值
# todo: 基于以上结论, 重要注意点: 在节点内部不要对state进行修改, 想要修改的变量统一在return时返回,交给langgraph本身对state进行操作,
# todo: 也就是节点内只读取state进行处理, 但不对state进行写入

```python
# 正确
return {"results": ["a"]}

# 错误
state["results"] += ["a"]
return {"results": state["results"]}
```
"""

import operator
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from typing_extensions import TypedDict


class State(TypedDict):
    results: Annotated[list, operator.add]


# ===== 方式1: 推荐，返回新值 =====
def node_a_return(state):
    print(f"  node_a 入参 results id: {id(state['results'])}, 值: {state['results']}")
    return {"results": ["a"]}

def node_b_return(state):
    print(f"  node_b 入参 results id: {id(state['results'])}, 值: {state['results']}")
    return {"results": ["b"]}

def node_c_return(state):
    print(f"  node_c 入参 results id: {id(state['results'])}, 值: {state['results']}")
    return {"results": ["c"]}


# ===== 方式2: 不推荐，修改 state =====
def node_a_mutate(state):
    print(f"  node_a 入参 results id: {id(state['results'])}, 值: {state['results']}")
    state["results"] += ["a"]
    print(f"  node_a 修改后 results id: {id(state['results'])}, 值: {state['results']}")
    return {"results": state["results"]}

def node_b_mutate(state):
    print(f"  node_b 入参 results id: {id(state['results'])}, 值: {state['results']}")
    state["results"] += ["b"]
    print(f"  node_b 修改后 results id: {id(state['results'])}, 值: {state['results']}")
    return {"results": state["results"]}

def node_c_mutate(state):
    print(f"  node_c 入参 results id: {id(state['results'])}, 值: {state['results']}")
    state["results"] += ["c"]
    print(f"  node_c 修改后 results id: {id(state['results'])}, 值: {state['results']}")
    return {"results": state["results"]}


def build_graph(a, b, c):
    graph = StateGraph(State)
    graph.add_node("node_a", a)
    graph.add_node("node_b", b)
    graph.add_node("node_c", c)
    graph.add_edge(START, "node_a")
    graph.add_edge(START, "node_b")
    graph.add_edge(["node_a", "node_b"], "node_c")
    graph.add_edge("node_c", END)
    return graph.compile()


print("===== 方式1: 推荐，返回新值 =====")
app1 = build_graph(node_a_return, node_b_return, node_c_return)
result1 = app1.invoke({"results": []})
print("最终结果:", result1)

print("\n===== 方式2: 不推荐，修改 state =====")
app2 = build_graph(node_a_mutate, node_b_mutate, node_c_mutate)
result2 = app2.invoke({"results": []})
print("最终结果:", result2)
