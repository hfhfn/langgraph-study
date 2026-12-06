# 第4章练习题

## 练习1：添加更多路由选项

在现有基础上添加两种新的问题类型：

- `code`: 编程相关问题 → 走 `code_answer` 节点
- `math`: 数学计算问题 → 走 `math_answer` 节点

## 练习2：添加回退节点

当分类不确定时，添加一个 `fallback` 节点：

```python
def route_by_type(state: AgentState) -> Literal[...]:
    question_type = state["question_type"]
    
    if question_type in ["simple", "complex", "casual", "code", "math"]:
        return f"{question_type}_answer"
    else:
        return "fallback"
```

## 练习3：链式路由

实现两级路由：

```
         ┌── 简单问题 ──→ 快速回答
START → 分类1          
         └── 复杂问题 ──→ 分类2 ──┬── 技术问题 → 技术回答
                                  └── 非技术问题 → 通用回答
```

## 思考题

1. 路由函数可以返回动态生成的节点名吗？
2. 如果路由函数返回了一个不存在的节点名会发生什么？
3. 条件边可以和普通边混用吗？

## 扩展挑战

实现一个"问题升级"机制：

```python
class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add]
    question_type: str
    response: str
    retry_count: int
```

- 如果用户对回答不满意（输入"不满意"），将问题类型升级
- simple → complex
- complex → expert（需要新增）
- 超过3次重试则结束

提示：需要一个额外的路由来判断是否需要重试。
