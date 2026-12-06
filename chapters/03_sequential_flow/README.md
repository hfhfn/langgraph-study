# 第3章：顺序流程

## 学习目标

- 构建多节点顺序执行的工作流
- 理解状态在多个节点间的流转
- 学会使用 `add_edge()` 连接节点

## 核心概念

### 多节点顺序执行

在实际应用中，一个任务往往需要多个步骤：

```
预处理 → 核心处理 → 后处理
```

每个步骤是一个独立的节点，通过边连接。

### add_edge()

连接两个节点，定义执行顺序：

```python
workflow.add_edge("node_a", "node_b")  # A执行完后执行B
workflow.add_edge("node_b", "node_c")  # B执行完后执行C
```

### 状态流转

状态在节点间自动传递：

```python
# 初始: {"text": "hello"}
# 节点A: return {"step": 1}  → {"text": "hello", "step": 1}
# 节点B: return {"done": True} → {"text": "hello", "step": 1, "done": True}
```

## 本节示例

三阶段问答处理：

1. **意图识别** - 分析用户问题的类型
2. **生成回答** - 基于意图调用LLM
3. **格式化输出** - 美化输出格式

```
START → analyze_intent → generate_answer → format_output → END
```

## 运行

```bash
python chapters/03_sequential_flow/code.py
```
