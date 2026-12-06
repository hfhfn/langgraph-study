# 第5章练习题

## 练习1：添加超时限制

在状态中添加"总耗时"字段，如果处理时间超过30秒则强制结束：

```python
import time

class AgentState(TypedDict):
    # ...
    start_time: float
    elapsed_time: float

def check_timeout_node(state: AgentState) -> dict:
    elapsed = time.time() - state["start_time"]
    return {"elapsed_time": elapsed}
```

## 练习2：渐进式温度调整

每次重试时降低LLM的温度，让回答更加确定性：

```python
def generate_answer_node(state: AgentState) -> dict:
    # 根据重试次数计算温度
    temperature = max(0.1, 0.7 - state["retry_count"] * 0.2)
    llm = get_llm(temperature=temperature)
    # ...
```

## 练习3：多维度质量检查

将质量检查扩展为多个维度：

```python
class QualityMetrics(TypedDict):
    accuracy: int      # 准确性 1-10
    completeness: int  # 完整性 1-10
    clarity: int       # 清晰度 1-10
    overall: int       # 总分

class AgentState(TypedDict):
    # ...
    quality_metrics: QualityMetrics
```

只有所有维度都达到6分以上才通过。

## 思考题

1. 循环结构和条件边的关系是什么？
2. 为什么需要 `increment_retry` 这样一个单独的节点？
3. 如果忘记增加重试计数，会发生什么？

## 扩展挑战

实现"人工审核"功能：

```python
def human_review_node(state: AgentState) -> dict:
    """
    让用户审核回答
    """
    print(f"\n当前回答: {state['answer']}")
    approval = input("满意吗？(y/n): ").strip().lower()
    
    if approval == 'y':
        return {"user_approved": True}
    else:
        feedback = input("请说明不满意的原因: ").strip()
        return {
            "user_approved": False,
            "quality_feedback": feedback
        }
```

流程变为：
```
生成 → AI质量检查 → 人工审核 → (不满意) → 重新生成
```
