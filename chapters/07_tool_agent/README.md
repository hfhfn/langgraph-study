# 第7章：工具智能体

## 学习目标

- 理解完整的 Agent + Tools 循环
- 学会处理多工具调用
- 实现智能决策的工具选择

## 核心概念

### Agent + Tools 模式

这是最常见的智能体模式：

```
         ┌─────────────────┐
         ↓                 │
START → Agent → 需要工具? ──┤ 是
         ↑        │        │
         │       否        │
         │        ↓        │
         │      END        │
         │                 │
         └── Tools执行 ────┘
```

### bind_tools()

将工具绑定到LLM，让LLM知道可以使用哪些工具：

```python
llm_with_tools = llm.bind_tools(tools)
```

绑定后，LLM的响应可能包含 `tool_calls` 字段。

### tool_calls

当LLM决定调用工具时，响应中会包含工具调用信息：

```python
response = llm_with_tools.invoke(messages)

if response.tool_calls:
    for tool_call in response.tool_calls:
        print(f"工具名: {tool_call['name']}")
        print(f"参数: {tool_call['args']}")
```

### 完整循环

1. 用户提问
2. Agent 分析问题，决定是否需要工具
3. 如果需要，调用相应工具
4. 工具返回结果
5. Agent 基于结果生成最终回答（或继续调用其他工具）

## 本节示例

增强版工具智能体：
- 自动选择合适的工具
- 支持多工具连续调用
- 记忆工具使用历史

## 运行

```bash
python chapters/07_tool_agent/code.py
```
