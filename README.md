# LangGraph 智能问答助手 - 渐进式学习教程

通过构建一个智能问答助手，循序渐进地学习 LangGraph 核心概念。

## 环境要求

- Python 3.10+
- LangGraph 1.x、LangChain 1.x（`requirements.txt` 已限定 1.x）

> 如果本地此前装的是 0.x 版本，先执行 `pip install -U -r requirements.txt` 升级。

## 模型配置

`config.py` 默认配置：

- 主模型：`glm-4.7-flash`（可用 `ZHIPU_MODEL` 覆盖）
- 备用模型：`glm-4.6`（可用 `ZHIPU_FALLBACK_MODEL` 覆盖）—— 主模型 429 限流、请求超时或服务端 5xx 时自动切换
- 工具调用场景下，主/备模型会绑定同一组工具

备用模型通过 LangChain 的 `Runnable.with_fallbacks()` 实现，无需在各节点里手写重试逻辑。

## 项目结构

```
langgraph-study/
├── chapters/                    # 学习章节
│   ├── 01_hello_langgraph/      # Hello LangGraph
│   ├── 02_state_memory/         # 状态与记忆
│   ├── 03_sequential_flow/      # 顺序流程
│   ├── 04_conditional_routing/  # 条件路由
│   ├── 05_loop_retry/           # 循环与重试
│   ├── 06_tools/                # 工具集成
│   ├── 07_tool_agent/           # 工具智能体
│   ├── 08_final_assistant/      # 完整助手
│   └── 09-test/                 # 实验练习（非正课：并行、Annotated、人工介入等）
├── utils/                       # 公共工具
├── docs/                        # 补充文档
├── config.py                    # 全局配置
└── requirements.txt             # 依赖
```

## 学习路径

| 章节 | 主题 | 核心概念 |
|------|------|----------|
| 01 | Hello LangGraph | StateGraph, Node, Edge, START/END |
| 02 | 状态与记忆 | 状态传递, 消息历史 |
| 03 | 顺序流程 | 多节点顺序执行 |
| 04 | 条件路由 | add_conditional_edges |
| 05 | 循环与重试 | 图的循环结构 |
| 06 | 工具集成 | @tool装饰器, ToolNode |
| 07 | 工具智能体 | bind_tools, 自动决策 |
| 08 | 完整助手 | 整合所有模式 |

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，填入你的智谱API Key
```

### 3. 运行示例

```bash
# 运行第一章示例
python chapters/01_hello_langgraph/code.py
```

## 核心概念速查

- **StateGraph**: 图的容器，管理整个工作流
- **State**: 使用 TypedDict 定义的状态，在节点间传递
- **Node**: 执行任务的函数，接收状态，返回状态更新
- **Edge**: 节点之间的连接，定义执行顺序
- **START**: 图的入口点
- **END**: 图的出口点
- **条件边**: 根据状态动态选择下一个节点

## 章节导读

每个章节包含：
- `README.md` - 学习目标和概念讲解
- `code.py` - 完整可运行代码
- `exercises.md` - 练习题

建议按顺序学习，每章代码都是在前一章基础上扩展。

## 依赖说明

- `langgraph` (1.x): 图工作流框架
- `langchain` (1.x): LLM应用框架
- `langchain-openai` (1.x): OpenAI兼容接口
- `langgraph-checkpoint`: 检查点与记忆（独立版本号，当前 4.x；09-test 使用 `InMemorySaver`）
- `python-dotenv`: 环境变量管理

## LangChain / LangGraph 1.x 说明

本项目按 1.x API 编写：

- `ToolNode` 仍从 `langgraph.prebuilt` 导入
- 检查点使用 `langgraph.checkpoint.memory.InMemorySaver`（`MemorySaver` 是它的旧别名）
- `START` / `END` 统一从 `langgraph.graph` 导入
- 如需使用预置 ReAct 智能体，1.x 使用 `langchain.agents.create_agent`；本项目为教学目的，仍手写 StateGraph
