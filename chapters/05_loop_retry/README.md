# 第5章：循环与重试

## 学习目标

- 实现图的循环结构
- 学会控制循环终止条件
- 理解迭代优化的模式

## 核心概念

### 循环结构

LangGraph 的图可以有循环，即节点可以返回到之前执行过的节点：

```
         ┌────────────────────┐
         ↓                    │
START → 生成回答 → 质量检查 → 不通过 ─┘
                      │
                    通过
                      ↓
                     END
```

### 实现循环

通过条件边返回已访问的节点：

```python
def should_retry(state: AgentState) -> Literal["regenerate", "end"]:
    if state["quality_ok"]:
        return "end"  # 走向END
    elif state["retry_count"] < 3:
        return "regenerate"  # 返回重新生成
    else:
        return "end"  # 超过重试次数，强制结束

workflow.add_conditional_edges(
    "quality_check",
    should_retry,
    {
        "regenerate": "generate",  # 回到生成节点
        "end": END,
    }
)
```

### 循环终止

避免无限循环的关键：
1. 设置最大重试次数
2. 定义清晰的终止条件
3. 状态中记录迭代次数

## 本节示例

回答生成与质量检查循环：

1. **生成回答** - LLM生成答案
2. **质量检查** - 评估回答质量
3. **判断是否重试** - 质量不通过则重新生成（最多3次）

## 运行

```bash
python chapters/05_loop_retry/code.py
```
