# AGENTS.md - AI 助手指南

本项目是 LangGraph 渐进式学习教程，通过构建智能问答助手学习 LangGraph 核心概念。

## 项目概述

- **语言**: Python 3.10+
- **框架**: LangGraph 1.x + LangChain 1.x
- **LLM**: 智谱 AI (OpenAI 兼容接口)，主模型 `glm-4.7-flash`，备用模型 `glm-4.6`（限流/超时/5xx 自动切换，均可用环境变量覆盖）

## 代码规范

- 使用 ruff 进行 linting 和格式化
- 中文注释和文档
- 类型注解使用 TypedDict

## 常用命令

```bash
# 安装依赖
pip install -r requirements.txt

# 运行示例（替换章节号）
python chapters/01_hello_langgraph/code.py

# 代码检查
ruff check .

# 代码格式化
ruff format .
```

## 项目结构

- `chapters/` - 8 个渐进式学习章节（01-08）+ `09-test/` 实验练习
- `utils/` - 公共工具模块（LLM 配置等）
- `docs/` - 补充文档（patterns.md, concepts.md）
- `config.py` - 全局配置

## 章节说明

| 章节 | 主题 | 核心概念 |
|------|------|----------|
| 01 | Hello LangGraph | StateGraph, Node, Edge |
| 02 | 状态与记忆 | 状态传递, 消息历史 |
| 03 | 顺序流程 | 多节点顺序执行 |
| 04 | 条件路由 | add_conditional_edges |
| 05 | 循环与重试 | 图的循环结构 |
| 06 | 工具集成 | @tool, ToolNode |
| 07 | 工具智能体 | bind_tools |
| 08 | 完整助手 | 整合所有模式 |

## 注意事项

- 环境变量在 `.env` 文件中配置（参考 `.env.example`）
- 依赖版本限定为 LangGraph 1.x / LangChain 1.x，代码按 1.x API 编写
- 每个章节包含 README.md、code.py、exercises.md
- 建议按顺序学习，章节之间有依赖关系
