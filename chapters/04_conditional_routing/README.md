# 第4章：条件路由

## 学习目标

- 学会使用 `add_conditional_edges()` 进行动态路由
- 理解路由函数的工作原理
- 构建基于条件分支的工作流

## 核心概念

### 条件边

根据当前状态动态决定下一个执行的节点：

```python
workflow.add_conditional_edges(
    "source_node",    # 从哪个节点出发
    route_function,   # 路由函数，决定走哪条路
    {
        "option_a": "node_a",  # 返回 "option_a" 时执行 node_a
        "option_b": "node_b",  # 返回 "option_b" 时执行 node_b
        END: END,              # 返回 END 时结束
    }
)
```

### 路由函数

路由函数接收状态，返回下一个节点的名称：

```python
from typing import Literal

def route_function(state: AgentState) -> Literal["node_a", "node_b", "end"]:
    if state["some_condition"]:
        return "node_a"
    else:
        return "node_b"
```

### 路由模式

```
         ┌── 简单问题 ──→ 直接回答 ──┐
START → 路由                          ├→ END
         └── 复杂问题 ──→ 深度分析 ──┘
```

## 本节示例

根据问题类型路由到不同的处理节点：

- **简单问题** → 快速回答
- **复杂问题** → 深度分析
- **闲聊** → 友好回应

## 运行

```bash
python chapters/04_conditional_routing/code.py
```
