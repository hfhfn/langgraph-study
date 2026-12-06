# LangGraph 常见模式参考

## 1. 顺序处理模式

适用于：有明确步骤的任务

```python
from langgraph.graph import StateGraph, START, END

workflow = StateGraph(State)
workflow.add_node("step1", step1_node)
workflow.add_node("step2", step2_node)
workflow.add_node("step3", step3_node)

workflow.add_edge(START, "step1")
workflow.add_edge("step1", "step2")
workflow.add_edge("step2", "step3")
workflow.add_edge("step3", END)
```

## 2. 路由模式

适用于：根据输入类型选择不同处理方式

```python
def route_by_type(state: State) -> Literal["path_a", "path_b"]:
    if state["type"] == "a":
        return "path_a"
    return "path_b"

workflow.add_conditional_edges(
    "classifier",
    route_by_type,
    {"path_a": "handler_a", "path_b": "handler_b"}
)
```

## 3. 循环重试模式

适用于：需要迭代优化的任务

```python
def should_retry(state: State) -> Literal["retry", "end"]:
    if state["success"]:
        return "end"
    if state["attempts"] >= 3:
        return "end"
    return "retry"

workflow.add_edge("process", "check")
workflow.add_conditional_edges("check", should_retry, {
    "retry": "process",
    "end": END
})
```

## 4. Agent + Tools 模式

适用于：需要调用外部工具的智能体

```python
from langgraph.prebuilt import ToolNode

def agent_node(state: State) -> dict:
    response = llm_with_tools.invoke(state["messages"])
    return {"messages": [response]}

def should_use_tools(state: State) -> Literal["tools", "end"]:
    if state["messages"][-1].tool_calls:
        return "tools"
    return "end"

workflow.add_node("agent", agent_node)
workflow.add_node("tools", ToolNode(tools))

workflow.add_conditional_edges("agent", should_use_tools, {
    "tools": "tools",
    "end": END
})
workflow.add_edge("tools", "agent")
```

## 5. 并行处理模式

适用于：多个独立任务可并行执行

```python
# LangGraph 会自动并行执行没有依赖的节点
workflow.add_edge("start", "task_a")
workflow.add_edge("start", "task_b")  # 与 task_a 并行

workflow.add_edge("task_a", "merge")
workflow.add_edge("task_b", "merge")  # 等待两个任务都完成
```

## 6. 子图模式

适用于：复杂任务的模块化

```python
def build_subgraph():
    sub_workflow = StateGraph(SubState)
    # ... 构建子图
    return sub_workflow.compile()

def subgraph_node(state: State) -> dict:
    sub_result = subgraph.invoke(state["sub_input"])
    return {"sub_output": sub_result}

workflow.add_node("subtask", subgraph_node)
```

## 7. 人机协作模式

适用于：需要人工审核的场景

```python
from langgraph.checkpoint.memory import MemorySaver

def human_review_node(state: State) -> dict:
    # 等待人工输入
    pass

workflow.add_node("review", human_review_node)

# 使用 checkpointer 保存状态
checkpointer = MemorySaver()
app = workflow.compile(checkpointer=checkpointer)
```

## 8. 错误处理模式

适用于：优雅处理异常

```python
def safe_node(state: State) -> dict:
    try:
        result = risky_operation(state)
        return {"result": result, "error": None}
    except Exception as e:
        return {"error": str(e)}

def route_on_error(state: State) -> Literal["retry", "fail", "continue"]:
    if state["error"]:
        if state["attempts"] < 3:
            return "retry"
        return "fail"
    return "continue"
```

## 9. 状态管理模式

### 累积模式
```python
class State(TypedDict):
    items: Annotated[list, add]  # 新元素追加到列表
```

### 替换模式
```python
class State(TypedDict):
    count: int  # 直接替换
```

### 合并模式
```python
class State(TypedDict):
    data: dict  # 字典合并
```

## 10. 调试模式

```python
# 打印每一步
for step in app.stream(initial_state):
    node_name = list(step.keys())[0]
    print(f"Node: {node_name}")
    print(f"State: {step[node_name]}")
```
