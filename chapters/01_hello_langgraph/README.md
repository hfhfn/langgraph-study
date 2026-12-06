# 第1章：Hello LangGraph

## 学习目标

- 理解 StateGraph 的概念
- 学会定义状态（State）
- 学会创建节点（Node）
- 学会连接边（Edge）
- 理解 START 和 END

## 核心概念

### StateGraph

StateGraph 是 LangGraph 的核心容器，它管理整个工作流的状态和执行流程。

```python
from langgraph.graph import StateGraph

workflow = StateGraph(StateSchema)
```

### State（状态）

状态是在节点之间传递的数据。使用 TypedDict 定义：

```python
from typing import TypedDict

class AgentState(TypedDict):
    question: str
    answer: str
```

### Node（节点）

节点是执行任务的函数。每个节点：
- 接收当前状态作为参数
- 返回状态更新（字典）

```python
def my_node(state: AgentState) -> dict:
    # 处理逻辑
    return {"answer": "处理结果"}
```

### Edge（边）

边定义节点之间的执行顺序：

```python
# 无条件边：总是从A到B
workflow.add_edge("node_a", "node_b")

# 入口边：从START开始
workflow.add_edge(START, "first_node")

# 出口边：结束执行
workflow.add_edge("last_node", END)
```

## 本节示例

创建最简单的图：
- 用户输入问题
- LLM 生成回答
- 返回结果

## 运行

```bash
python chapters/01_hello_langgraph/code.py
```
