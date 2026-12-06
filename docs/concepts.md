# LangGraph 核心概念速查

## StateGraph

图的容器，管理整个工作流。

```python
from langgraph.graph import StateGraph

workflow = StateGraph(StateSchema)
```

## State（状态）

在节点间传递的数据。

```python
from typing import TypedDict, Annotated
from operator import add

class State(TypedDict):
    messages: Annotated[list, add]  # 累积追加
    count: int                       # 直接替换
```

## Node（节点）

执行任务的函数。

```python
def my_node(state: State) -> dict:
    # 处理逻辑
    return {"key": "value"}  # 返回状态更新
```

添加到图：
```python
workflow.add_node("node_name", my_node)
```

## Edge（边）

连接节点，定义执行顺序。

```python
# 普通边
workflow.add_edge("node_a", "node_b")

# 入口边
workflow.add_edge(START, "first_node")

# 出口边
workflow.add_edge("last_node", END)
```

## Conditional Edges（条件边）

根据条件动态路由。

```python
from typing import Literal

def route_func(state: State) -> Literal["a", "b"]:
    if state["condition"]:
        return "a"
    return "b"

workflow.add_conditional_edges(
    "source_node",
    route_func,
    {
        "a": "node_a",
        "b": "node_b",
    }
)
```

## Compile & Run

编译并运行图。

```python
app = workflow.compile()

# 同步运行
result = app.invoke({"input": "value"})

# 流式运行
for step in app.stream({"input": "value"}):
    print(step)
```

## Tool Integration

集成工具。

```python
from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode

@tool
def my_tool(arg: str) -> str:
    """工具描述"""
    return "result"

tools = [my_tool]
tool_node = ToolNode(tools)

# 绑定到LLM
llm_with_tools = llm.bind_tools(tools)
```

## Messages

常用消息类型。

```python
from langchain_core.messages import (
    HumanMessage,   # 用户消息
    AIMessage,      # AI消息
    SystemMessage,  # 系统提示
    ToolMessage,    # 工具返回
)
```

## 常用模式

### 单节点图
```
START → Node → END
```

### 顺序流程
```
START → A → B → C → END
```

### 条件分支
```
       ┌→ B →┐
START →路由   ├→ END
       └→ C →┘
```

### 循环
```
       ┌─────┐
       ↓     │
START → A → B ─┘（条件满足时）
           │
           ↓
          END（条件不满足）
```

### Agent + Tools
```
         ┌──────────┐
         ↓          │
START → Agent → Tools┘
         │
         ↓
        END
```
