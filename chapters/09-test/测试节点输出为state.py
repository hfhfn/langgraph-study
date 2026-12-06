from typing import TypedDict, Optional

from langgraph.constants import START, END
from langgraph.graph import StateGraph


class State(TypedDict):
    user_input: str
    processed_data: Optional[dict]
    error: Optional[dict]
    retry_count: int
    # 存储上下文信息(可以通过一个通用的context变量在node之间使用k:v传递上下文)
    context: dict


# 验证错误处理后的state
def _test_error_handling():
    """测试错误处理后的state是否包含信息"""

    def error_node(state: State) -> State:
        try:
            if not state["user_input"]:
                raise ValueError("输入为空")
            # return {**state, "processed_data": {"result": state["user_input"]}}
            return {"processed_data": {"result": state["user_input"]}}
        except Exception as e:
            # ✅ 正确：返回的字典会被作为新state
            return {
                # **state,
                "error": {"message": str(e)},
                "processed_data": None,
                # "test": "test", # 添加state不存在的字段没有意义
                "context": {"test": "test"},  # 可以这样传递变量
            }

    def validate_state(state: State):
        print("error", state["error"])
        print("user_input", state["user_input"])
        print("retry_count", state["retry_count"])
        # print("test", state["test"])
        if state.get("context"):
            print("test", state.get("context").get("test"))
        print("processed_data", state["processed_data"])

        return state

    graph = StateGraph(State)
    graph.add_node("process", error_node)
    graph.add_node("validate", validate_state)
    graph.add_edge(START, "process")
    graph.add_edge("process", "validate")
    graph.add_edge("validate", END)

    app = graph.compile()

    # 测试错误情况
    result = app.invoke({
        # "user_input": "",
        "user_input": "你好",
        "processed_data": None,
        "error": None,
        "retry_count": 0
    })

    # print("错误后的state:")
    # print(f"error字段: {result['error']}")  # ✅ 能拿到
    # print(f"user_input: {result['user_input']}")  # ✅ 能拿到
    # print(f"retry_count: {result['retry_count']}")  # ✅ 能拿到


if __name__ == '__main__':
    # _test_error_handling()

    # result = State()
    # result.update({"user_input": "你好",
    #                   "error": None,
    #                   "test": "test", })

    result = State(**{"user_input": "你好",
                      "error": None,
                      "test": "test", })
    print(result["error"])
    print(result["test"])
    print(State.__annotations__)
