# LangGraph 智能问答助手 - 渐进式学习教程

通过构建一个智能问答助手，循序渐进地学习 LangGraph 核心概念。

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

- `langgraph`: 图工作流框架
- `langchain`: LLM应用框架
- `langchain-openai`: OpenAI兼容接口
- `python-dotenv`: 环境变量管理
