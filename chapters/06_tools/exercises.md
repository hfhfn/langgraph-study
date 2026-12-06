# 第6章练习题

## 练习1：添加天气工具

创建一个模拟的天气查询工具：

```python
@tool
def get_weather(city: str) -> str:
    """
    查询指定城市的天气。
    
    Args:
        city: 城市名称
    
    Returns:
        天气信息
    """
    # 模拟天气数据
    weather_data = {
        "北京": "晴天，温度15°C",
        "上海": "多云，温度18°C",
        "广州": "小雨，温度22°C",
    }
    return weather_data.get(city, f"未找到{city}的天气信息")
```

## 练习2：添加URL编码工具

```python
@tool
def url_encode(text: str) -> str:
    """
    将文本进行URL编码。
    
    Args:
        text: 要编码的文本
    
    Returns:
        URL编码后的字符串
    """
    import urllib.parse
    return urllib.parse.quote(text)
```

## 练习3：创建复合工具

创建一个"数学助手"工具，可以处理更复杂的数学问题：

```python
@tool
def math_helper(operation: str, a: float, b: float) -> str:
    """
    执行数学运算。
    
    支持的操作：add(加), subtract(减), multiply(乘), divide(除), power(幂)
    
    Args:
        operation: 运算类型
        a: 第一个数
        b: 第二个数
    
    Returns:
        运算结果
    """
    pass
```

## 思考题

1. 工具的描述（docstring）为什么很重要？
2. `bind_tools` 做了什么？
3. ToolMessage 和 AIMessage 有什么区别？

## 扩展挑战

创建一个"系统命令"工具集，模拟执行一些安全的系统操作：

```python
@tool
def list_files(directory: str = ".") -> str:
    """列出目录中的文件"""
    pass

@tool
def read_file(filename: str) -> str:
    """读取文件内容"""
    pass

@tool
def write_file(filename: str, content: str) -> str:
    """写入文件内容"""
    pass
```

注意：这是模拟操作，不需要真正执行系统命令。
