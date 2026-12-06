# 第7章练习题

## 练习1：添加工具使用日志

在状态中添加工具使用历史，记录每次调用的详情：

```python
from typing import List
from pydantic import BaseModel

class ToolUsage(BaseModel):
    tool_name: str
    args: dict
    result: str
    timestamp: str

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    tool_call_count: int
    tool_history: List[ToolUsage]
```

## 练习2：工具调用限制

为不同类型的工具设置不同的调用限制：

```python
TOOL_LIMITS = {
    "calculator": 10,      # 计算可以多用
    "get_current_time": 1, # 时间查一次就够了
    "generate_random_number": 5,
}
```

## 练习3：工具优先级

当多个工具都可能适用时，让Agent优先选择特定工具：

```python
def select_best_tool(question: str, available_tools: list) -> str:
    """
    根据问题内容选择最合适的工具
    """
    pass
```

## 练习4：工具结果缓存

缓存工具结果，避免重复调用：

```python
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    tool_call_count: int
    tool_cache: dict  # {"tool_name:args_hash": "result"}

def cached_tool_call(tool_name: str, args: dict, cache: dict) -> str:
    """
    检查缓存，如果存在则返回缓存结果
    """
    cache_key = f"{tool_name}:{hash(frozenset(args.items()))}"
    if cache_key in cache:
        return cache[cache_key]
    # 否则调用工具并缓存
    pass
```

## 思考题

1. 为什么工具调用需要循环回Agent节点？
2. 限制工具调用次数有什么意义？
3. 如何判断Agent是否"正确"使用了工具？

## 扩展挑战

实现一个"工具推荐"功能：

1. 当用户问题不明确时，Agent应该询问用户需要什么
2. 当没有合适工具时，Agent应该说明无法使用工具
3. 当有多个工具可选时，Agent应该解释为什么选择某个工具

```python
def agent_node(state: AgentState) -> dict:
    """
    增强的Agent节点
    """
    # 1. 分析问题
    # 2. 检查是否有合适的工具
    # 3. 如果有多个选择，说明理由
    # 4. 如果没有合适的工具，直接回答
    pass
```
