# 第6章：工具集成

## 学习目标

- 学会使用 `@tool` 装饰器定义工具
- 理解 `ToolNode` 的工作原理
- 掌握工具调用的基本流程

## 核心概念

### 什么是工具？

工具（Tool）是LLM可以调用的外部函数，用于扩展AI的能力：
- 搜索网络
- 执行计算
- 查询数据库
- 调用API

### @tool 装饰器

使用装饰器将普通函数转换为工具：

```python
from langchain_core.tools import tool

@tool
def calculator(expression: str) -> str:
    """
    计算数学表达式
    
    Args:
        expression: 数学表达式，如 "2 + 3 * 4"
    
    Returns:
        计算结果
    """
    return str(eval(expression))
```

### ToolNode

LangGraph 提供的专门处理工具调用的节点：

```python
from langgraph.prebuilt import ToolNode

tools = [calculator, search_tool]
tool_node = ToolNode(tools)
```

### 工具调用流程

```
用户问题 → LLM决策(是否需要工具) → 调用工具 → 返回结果 → LLM生成最终回答
```

## 本节示例

创建几个实用工具：
- **计算器** - 执行数学计算
- **获取时间** - 获取当前时间
- **生成随机数** - 生成指定范围的随机数

## 运行

```bash
python chapters/06_tools/code.py
```
