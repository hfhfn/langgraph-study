import sys

sys.path.insert(0, ".")

from datetime import datetime, timezone
import random
from typing import Annotated

from langchain_core.tools import tool
from langgraph.prebuilt import ToolNode


@tool
def calculator(expression: str) -> str:
    """
    计算数学表达式。

    支持基本的数学运算：加(+)、减(-)、乘(*)、除(/)、幂(**)。

    Args:
        expression: 数学表达式，如 "2 + 3 * 4" 或 "(10 - 2) / 2"

    Returns:
        计算结果
    """
    try:
        allowed_chars = set("0123456789+-*/.() ")
        if not all(c in allowed_chars for c in expression):
            return "错误：表达式包含不允许的字符"

        result = eval(expression)
        return f"计算结果: {result}"
    except Exception as e:
        return f"计算错误: {str(e)}"


@tool
def get_current_time(timezone: str = "local") -> str:
    """
    获取当前时间。

    Args:
        timezone: 时区，默认为本地时间。支持 "local", "utc"

    Returns:
        当前时间的字符串表示
    """
    if timezone.lower() == "utc":
        now = datetime.now(timezone.utc)
        return f"当前UTC时间: {now.strftime('%Y-%m-%d %H:%M:%S')}"
    else:
        now = datetime.now()
        return f"当前本地时间: {now.strftime('%Y-%m-%d %H:%M:%S')}"


@tool
def generate_random_number(min_val: int, max_val: int) -> str:
    """
    生成指定范围内的随机整数。

    Args:
        min_val: 最小值
        max_val: 最大值

    Returns:
        生成的随机数
    """
    if min_val > max_val:
        return "错误：最小值不能大于最大值"

    result = random.randint(min_val, max_val)
    return f"随机数({min_val}-{max_val}): {result}"


@tool
def word_count(text: str) -> str:
    """
    统计文本的字符数和单词数。

    Args:
        text: 要统计的文本

    Returns:
        统计结果
    """
    char_count = len(text)
    word_count = len(text.split())
    return f"字符数: {char_count}, 单词数: {word_count}"


@tool
def unit_converter(value: float, from_unit: str, to_unit: str) -> str:
    """
    单位转换器。

    支持的转换：
    - 长度: m(米), km(千米), mile(英里), ft(英尺)
    - 重量: kg(千克), g(克), lb(磅)
    - 温度: c(摄氏), f(华氏), k(开尔文)

    Args:
        value: 要转换的数值
        from_unit: 原始单位
        to_unit: 目标单位

    Returns:
        转换结果
    """
    from_unit = from_unit.lower()
    to_unit = to_unit.lower()

    length_units = {"m": 1, "km": 1000, "mile": 1609.34, "ft": 0.3048}
    weight_units = {"kg": 1, "g": 0.001, "lb": 0.453592}

    if from_unit in length_units and to_unit in length_units:
        meters = value * length_units[from_unit]
        result = meters / length_units[to_unit]
        return f"{value} {from_unit} = {result:.4f} {to_unit}"

    if from_unit in weight_units and to_unit in weight_units:
        kg = value * weight_units[from_unit]
        result = kg / weight_units[to_unit]
        return f"{value} {from_unit} = {result:.4f} {to_unit}"

    if from_unit == "c" and to_unit == "f":
        result = value * 9 / 5 + 32
        return f"{value}°C = {result:.2f}°F"
    if from_unit == "f" and to_unit == "c":
        result = (value - 32) * 5 / 9
        return f"{value}°F = {result:.2f}°C"
    if from_unit == "c" and to_unit == "k":
        result = value + 273.15
        return f"{value}°C = {result:.2f}K"
    if from_unit == "k" and to_unit == "c":
        result = value - 273.15
        return f"{value}K = {result:.2f}°C"

    return f"不支持的转换: {from_unit} -> {to_unit}"


def get_all_tools():
    """
    获取所有工具的列表
    """
    return [
        calculator,
        get_current_time,
        generate_random_number,
        word_count,
        unit_converter,
    ]


def create_tool_node():
    """
    创建工具节点
    """
    tools = get_all_tools()
    return ToolNode(tools)


def print_tool_info():
    """
    打印所有工具的信息
    """
    tools = get_all_tools()
    print("=" * 50)
    print("可用工具列表:")
    print("=" * 50)
    for t in tools:
        print(f"\n🔧 {t.name}")
        print(f"   描述: {t.description}")
    print("\n" + "=" * 50)


if __name__ == "__main__":
    print_tool_info()
