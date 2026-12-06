# 第2章练习题

## 练习1：添加系统提示

在对话开始前添加一条系统消息，设定AI的角色：

```python
from langchain_core.messages import SystemMessage

# 在main()中，初始化state时添加：
state["messages"] = [
    SystemMessage(content="你是一个友好的助手，喜欢用比喻来解释概念。")
]
```

测试效果，看AI是否会按照设定的角色回答。

## 练习2：限制历史长度

创建一个节点来限制消息历史的长度，只保留最近N轮对话：

```python
def trim_history(state: AgentState) -> dict:
    # 保留最近10条消息
    # 注意：第一条系统消息要保留
    pass
```

## 练习3：添加对话摘要

创建一个节点，当对话超过一定长度时，让LLM生成摘要：

```python
def summarize_node(state: AgentState) -> dict:
    # 如果消息太多，生成摘要替换旧消息
    # 返回包含摘要的新消息列表
    pass
```

## 思考题

1. 为什么 `messages` 字段要使用 `Annotated[list[BaseMessage], add]`？
2. 如果不使用 `Annotated`，会发生什么问题？
3. 节点返回的 `{"messages": [new_message]}` 是如何与原有消息合并的？

## 思考题答案

### 1. 为什么 `messages` 字段要使用 `Annotated[list[BaseMessage], add]`？

**答案：**
使用 `Annotated[list[BaseMessage], add]` 是为了指定状态合并策略。

- **`Annotated` 的作用**：为类型添加元数据，告诉 LangGraph 如何处理这个字段
- **`add` 合并器**：专门用于列表类型的增量合并

```python
from typing import Annotated
from langgraph.graph.message import add_messages

# 正确的定义方式
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]  # 使用add合并器

# 节点函数返回
return {"messages": [HumanMessage(content="你好")]}

# LangGraph会自动将新消息追加到现有消息列表中
# 结果：[SystemMessage, HumanMessage]
```

**如果不使用 `add` 合并器会发生什么：**
```python
# 错误示例
class AgentState(TypedDict):
    messages: list[BaseMessage]  # 没有指定合并策略

# 节点返回
return {"messages": [HumanMessage(content="你好")]}

# 结果：会完全替换原有的消息列表，丢失历史记录！
```

### 2. 如果不使用 `Annotated`，会发生什么问题？

**答案：**
如果不使用 `Annotated` 指定合并策略，会出现以下严重问题：

1. **消息覆盖问题**：
```python
# 问题示例
class AgentState(TypedDict):
    messages: list[BaseMessage]  # 缺少合并策略

# 第一次交互
state = {"messages": [SystemMessage(content="你是助手")]}

# 节点1返回
result1 = {"messages": [HumanMessage(content="你好")]}
# state.messages 变成 [HumanMessage] - 系统消息丢失！

# 节点2返回
result2 = {"messages": [AIMessage(content="你好！")]}
# state.messages 变成 [AIMessage] - 之前的所有消息都丢失！
```

2. **对话历史断裂**：
- 每次节点执行都会清空之前的对话历史
- LLM无法看到完整的上下文
- 对话失去连贯性

3. **记忆功能失效**：
- 无法维持多轮对话
- 每次都是全新的开始

### 3. 节点返回的 `{"messages": [new_message]}` 是如何与原有消息合并的？

**答案：**
LangGraph 使用 `add_messages` 合并器来处理消息合并：

```python
# 内部处理过程
existing_messages = [SystemMessage(content="你是助手")]
new_messages = [HumanMessage(content="你好")]

# add_messages 合并器的工作原理
merged = add_messages(existing_messages, new_messages)
# 结果：[SystemMessage, HumanMessage]
```

**详细流程：**
1. **获取当前状态**：从 state 中取出现有的 messages 列表
2. **应用合并器**：使用 `add_messages` 函数合并新旧消息
3. **更新状态**：将合并后的结果存回 state

```python
# 实际的内部实现示意
def node_execution(state: AgentState) -> dict:
    # 1. 获取现有消息
    existing = state.get("messages", [])
    
    # 2. 生成新消息
    new_msg = HumanMessage(content="用户输入")
    
    # 3. 返回增量更新
    return {"messages": [new_msg]}
    # LangGraph 自动使用 add_messages 合并

# 最终结果：existing + [new_msg]
```

**关键优势：**
- ✅ 保持对话历史完整性
- ✅ 支持增量更新
- ✅ 自动处理消息顺序
- ✅ 避免手动管理复杂性

## 扩展挑战

实现一个带有"记忆管理"功能的对话系统：
- 添加用户名称到状态中
- 在对话中记住并使用用户名称
- 实现清除历史的命令（输入 "clear"）

```python
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    user_name: str  # 新增字段
```

## 扩展挑战解答

### 完整实现代码：

```python
from typing import Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import (
    BaseMessage, HumanMessage, AIMessage, SystemMessage
)
from typing_extensions import TypedDict

# 1. 定义增强的状态
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    user_name: str

# 2. 初始化节点 - 设置用户名称和系统提示
def initialize_node(state: AgentState) -> dict:
    """初始化对话，设置用户名称和系统角色"""
    user_name = state.get("user_name", "用户")
    
    system_prompt = f"""你是一个友好的助手，正在与{user_name}对话。
请记住用户的名字并在回答中适当使用。
保持友好和专业的语调。"""
    
    return {
        "messages": [SystemMessage(content=system_prompt)],
        "user_name": user_name
    }

# 3. 处理用户输入节点
def process_input_node(state: AgentState) -> dict:
    """处理用户输入，检查特殊命令"""
    messages = state["messages"]
    last_message = messages[-1]  # 获取最新的人类消息
    
    # 检查是否是清除命令
    if isinstance(last_message, HumanMessage):
        content = last_message.content.strip().lower()
        if content == "clear":
            user_name = state["user_name"]
            # 返回新的初始化状态
            system_prompt = f"""对话历史已清除。你是一个友好的助手，正在与{user_name}对话。
请记住用户的名字并在回答中适当使用。"""
            return {
                "messages": [SystemMessage(content=system_prompt)]
            }
    
    # 正常处理，无需特殊操作
    return {}

# 4. 回答节点
def answer_node(state: AgentState) -> dict:
    """生成AI回答"""
    from utils.llm import get_llm
    
    llm = get_llm()
    response = llm.invoke(state["messages"])
    
    return {"messages": [response]}

# 5. 构建图
workflow = StateGraph(AgentState)

# 添加节点
workflow.add_node("initialize", initialize_node)
workflow.add_node("process_input", process_input_node)
workflow.add_node("answer", answer_node)

# 设置边
workflow.add_edge(START, "initialize")
workflow.add_edge("initialize", "process_input")
workflow.add_edge("process_input", "answer")
workflow.add_edge("answer", END)

# 编译图
app = workflow.compile()

# 6. 使用示例
def chat_with_memory():
    print("=== 记忆管理对话系统 ===")
    print("输入 'clear' 可以清除对话历史")
    print("输入 'quit' 退出程序\n")
    
    # 初始化状态
    initial_state = {"user_name": "小明"}
    
    while True:
        user_input = input("你: ").strip()
        
        if user_input.lower() == 'quit':
            print("再见！")
            break
        
        if user_input:
            # 更新状态
            initial_state["messages"] = [
                HumanMessage(content=user_input)
            ]
            
            # 执行图
            result = app.invoke(initial_state)
            
            # 输出AI回答
            ai_message = result["messages"][-1]
            print(f"AI: {ai_message.content}\n")
            
            # 更新状态以保持连续性
            initial_state = result

if __name__ == "__main__":
    chat_with_memory()
```

### 关键特性说明：

1. **用户名称记忆**：
   - 在状态中存储 `user_name`
   - 系统提示中使用用户名
   - AI会在回答中自然地称呼用户

2. **历史清除功能**：
   - 检测特殊命令 "clear"
   - 重新初始化系统消息
   - 保持用户名不变

3. **状态管理**：
   - 使用 `add_messages` 合并器维护对话历史
   - 每次交互后更新状态
   - 支持多轮连续对话

### 测试示例：

```
=== 记忆管理对话系统 ===
输入 'clear' 可以清除对话历史
输入 'quit' 退出程序

你: 你好，我是小明
AI: 你好小明！很高兴认识你。有什么我可以帮助你的吗？

你: 我想了解Python
AI: 小明，我很乐意为你介绍Python！Python是一门非常受欢迎的编程语言...

你: clear
AI: 对话历史已清除。你是一个友好的助手，正在与小明对话。
请记住用户的名字并在回答中适当使用。

你: 你好
AI: 你好小明！我们又见面了。有什么我可以帮助你的吗？
```

### 扩展建议：

1. **持久化存储**：将对话历史保存到文件或数据库
2. **个性化设置**：允许用户自定义AI性格
3. **上下文窗口管理**：自动管理长对话的历史长度
4. **多用户支持**：为不同用户维护独立的记忆
