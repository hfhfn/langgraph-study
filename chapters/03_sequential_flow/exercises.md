# 第3章练习题

## 练习1：添加验证节点

在 `analyze_intent` 之前添加一个 `validate_input` 节点：

```python
def validate_input_node(state: AgentState) -> dict:
    """
    验证输入是否有效
    - 检查是否为空
    - 检查是否过短
    - 检查是否包含敏感词
    """
    pass
```

如果输入无效，在状态中标记，后续节点可以据此跳过处理。

## 练习2：添加情感分析节点

在意图识别之后添加情感分析：

```python
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    intent: str
    sentiment: str  # 新增：positive/negative/neutral
    formatted_answer: str
```

## 练习3：多语言处理

添加语言检测节点，根据用户输入语言调整回答：

```python
class AgentState(TypedDict):
    # ...
    detected_language: str  # zh, en, ja, etc.
```

## 思考题

1. 三个节点之间的状态是如何传递的？
2. 如果某个节点抛出异常，会发生什么？
3. 顺序执行的节点可以并行化吗？什么情况下可以？

## 扩展挑战

实现一个"质量检查"流程：

```
意图识别 → 生成回答 → 质量检查 → 格式化
```

质量检查节点评估回答质量：
- 是否回答了问题
- 回答长度是否合适
- 是否包含有用信息

在状态中记录质量分数，在格式化输出中显示。
