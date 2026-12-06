# 第2章：状态与记忆

## 学习目标

- 理解状态在节点间如何传递
- 学会使用消息历史实现多轮对话
- 理解状态累积与更新机制

## 核心概念

### 状态传递

在 LangGraph 中，状态是节点之间共享数据的唯一方式：

```
初始状态 → 节点A (读取+更新) → 节点B (读取+更新) → 最终状态
```

### 消息历史

使用 `messages` 列表存储对话历史：

```python
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

class AgentState(TypedDict):
    messages: list[BaseMessage]
```

### 状态更新策略

节点返回的字典会与现有状态**合并**：

```python
# 初始状态: {"count": 0, "name": "test"}
# 节点返回: {"count": 1}
# 合并后: {"count": 1, "name": "test"}  # name保留，count更新
```

### Annotated 类型

对于列表等需要累积的字段，使用 `Annotated`：

```python
from typing import Annotated
from operator import add

class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]  # 自动追加而非替换
```

## 本节示例

实现多轮对话：
- 维护消息历史
- 每轮对话都能看到之前的上下文
- 实现真正的"记忆"功能

## 运行

```bash
python chapters/02_state_memory/code.py
```
