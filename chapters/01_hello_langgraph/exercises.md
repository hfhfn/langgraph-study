# 第1章练习题

## 练习1：修改状态

在 `AgentState` 中添加一个 `mood` 字段，在回答前根据问题判断情绪（积极/消极/中性）。

提示：
```python
class AgentState(TypedDict):
    question: str
    answer: str
    mood: str  # 新增字段

def detect_mood(state: AgentState) -> dict:
    # 实现情绪检测
    pass
```

## 练习2：添加处理节点

在 `answer` 节点之前添加一个 `process_question` 节点，用于：
- 去除问题首尾空格
- 将问题转换为小写（如果是英文）

## 练习3：添加格式化节点

在 `answer` 节点之后添加一个 `format_answer` 节点，用于：
- 确保回答以句号结尾
- 限制回答长度

## 思考题

1. 为什么节点函数返回的是 `dict` 而不是完整的 `AgentState`？
2. `START` 和 `END` 是什么类型？为什么要使用它们？
3. 如果忘记添加 `add_edge(START, ...)` 会发生什么？

## 思考题答案

### 1. 为什么节点函数返回的是 `dict` 而不是完整的 `AgentState`？

**答案：**
- **增量更新机制**：LangGraph 采用增量更新的方式，节点函数只需要返回需要修改的字段，而不是整个状态对象
- **性能优化**：避免不必要的状态复制，只传递变化的部分
- **灵活性**：允许节点只关注自己负责的状态字段，降低耦合度
- **类型安全**：通过返回字典，可以明确指定哪些字段被更新

```python
# 正确的做法 - 只返回需要更新的字段
def answer_node(state: AgentState) -> dict:
    return {"answer": "这是回答"}

# 错误的做法 - 不需要返回完整状态
def answer_node(state: AgentState) -> AgentState:
    state["answer"] = "这是回答"
    return state  # 这样做是不必要的
```

### 2. `START` 和 `END` 是什么类型？为什么要使用它们？

**答案：**
- **类型**：`START` 和 `END` 是 LangGraph 框架定义的特殊标记（Sentinel objects）
- **作用**：
  - `START`：表示图的入口点，所有工作流都从这里开始
  - `END`：表示图的结束点，到达这里时工作流终止

```python
from langgraph.graph import START, END

# 在图中使用
graph.add_edge(START, "first_node")  # 从开始到第一个节点
graph.add_edge("last_node", END)     # 从最后一个节点到结束
```

**为什么要使用它们：**
- **标准化**：提供统一的入口和出口标识
- **清晰性**：让图的结构更加直观易懂
- **框架要求**：LangGraph 需要知道工作流的起点和终点

### 3. 如果忘记添加 `add_edge(START, ...)` 会发生什么？

**答案：**
如果忘记添加从 `START` 开始的边，会出现以下问题：

1. **编译错误**：
```python
# 错误示例
graph = StateGraph(AgentState)
graph.add_node("answer", answer_node)
graph.add_edge("answer", END)
# 忘记了：graph.add_edge(START, "answer")

app = graph.compile()  # 这里会报错！
```

2. **具体错误信息**：
```
ValueError: Graph has unreachable nodes: {'answer'}. 
Graphs must have a path from START to all nodes.
```

3. **根本原因**：
- LangGraph 要求每个节点都必须可以从 `START` 到达
- 这确保了图是连通的，没有孤立的节点
- 框架需要知道从哪里开始执行工作流

**正确的做法：**
```python
# 正确的图结构
graph = StateGraph(AgentState)
graph.add_node("answer", answer_node)
graph.add_edge(START, "answer")  # 必须添加这行
graph.add_edge("answer", END)
app = graph.compile()  # 现在可以正常编译
```

## 扩展挑战

尝试创建一个有两个处理节点的图：
- `question_node`: 处理问题
- `answer_node`: 生成回答

然后用边连接它们：START → question_node → answer_node → END
