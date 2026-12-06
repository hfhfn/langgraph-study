from langchain_core.runnables import Runnable
from langchain_openai import ChatOpenAI
from openai import APITimeoutError, InternalServerError, RateLimitError

import config

# 主模型限流（429）、超时或服务端 5xx 时，自动切换到备用模型
FALLBACK_EXCEPTIONS = (RateLimitError, APITimeoutError, InternalServerError)


def _build_llm(
    model_name: str,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> ChatOpenAI:
    """按指定模型名构建一个 ChatOpenAI 实例。"""
    return ChatOpenAI(
        model=model_name,
        api_key=config.ZHIPU_API_KEY,
        base_url=config.ZHIPU_API_BASE,
        # 不能用 `or`：temperature=0 是合法值，会被误判为未传入
        temperature=config.MODEL_TEMPERATURE if temperature is None else temperature,
        max_tokens=config.MAX_TOKENS if max_tokens is None else max_tokens,
        timeout=config.REQUEST_TIMEOUT,
        max_retries=config.MAX_RETRIES,
    )


def get_llm(
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> Runnable:
    """
    获取配置好的 LLM（带备用模型）

    主模型遇到限流、超时或服务端 5xx 时，会自动切换到 config.FALLBACK_MODEL_NAME。

    Args:
        temperature: 温度参数，控制随机性
        max_tokens: 最大token数

    Returns:
        带 fallback 的 Runnable
    """
    primary = _build_llm(config.MODEL_NAME, temperature, max_tokens)
    fallback = _build_llm(config.FALLBACK_MODEL_NAME, temperature, max_tokens)
    return primary.with_fallbacks(
        [fallback],
        exceptions_to_handle=FALLBACK_EXCEPTIONS,
    )


def get_llm_with_tools(
    tools: list,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> Runnable:
    """
    获取绑定了工具的 LLM（主/备模型绑定同一组工具）

    Args:
        tools: 工具列表
        temperature: 温度参数
        max_tokens: 最大token数

    Returns:
        绑定工具并带 fallback 的 Runnable
    """
    primary = _build_llm(config.MODEL_NAME, temperature, max_tokens).bind_tools(tools)
    fallback = _build_llm(
        config.FALLBACK_MODEL_NAME, temperature, max_tokens
    ).bind_tools(tools)
    return primary.with_fallbacks(
        [fallback],
        exceptions_to_handle=FALLBACK_EXCEPTIONS,
    )
