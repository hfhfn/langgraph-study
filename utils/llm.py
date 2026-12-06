from langchain_openai import ChatOpenAI
import config


def get_llm(temperature: float = None, max_tokens: int = None) -> ChatOpenAI:
    """
    获取配置好的LLM实例

    Args:
        temperature: 温度参数，控制随机性
        max_tokens: 最大token数

    Returns:
        ChatOpenAI实例
    """
    return ChatOpenAI(
        model=config.MODEL_NAME,
        api_key=config.ZHIPU_API_KEY,
        base_url=config.ZHIPU_API_BASE,
        # 不能用 `or`：temperature=0 是合法值，会被误判为未传入
        temperature=config.MODEL_TEMPERATURE if temperature is None else temperature,
        max_tokens=config.MAX_TOKENS if max_tokens is None else max_tokens,
    )


def get_llm_with_tools(tools: list, temperature: float = None) -> ChatOpenAI:
    """
    获取绑定了工具的LLM实例

    Args:
        tools: 工具列表
        temperature: 温度参数

    Returns:
        绑定工具后的ChatOpenAI实例
    """
    llm = get_llm(temperature=temperature)
    return llm.bind_tools(tools)
