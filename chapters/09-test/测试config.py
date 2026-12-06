from langgraph.graph import StateGraph, END
from langchain_core.runnables import RunnableConfig, RunnableLambda
# from langgraph.types import RunnableConfig
# from langgraph.constants import END

# 方式1：直接传字典 ✅
config1 = {
    "tenant_id": "tenant_123",
    "user_id": "user_456",
    "thread_id": "thread_001"
}

# 方式2：传带有configurable的字典 ✅
config2 = {
    "configurable": {
        "tenant_id": "tenant_123",
        "user_id": "user_456",
        "thread_id": "thread_001"
    }
}

# 方式3：传RunnableConfig对象 ✅
config3 = RunnableConfig(
    configurable={
        "tenant_id": "tenant_123",
        "user_id": "user_456",
        "thread_id": "thread_001"
    }
)


# 在节点中访问时，三种方式都可以获取到值
"""
两种方式传入config:
1. 用RunnableLambda装饰node
2. config用RunnableConfig注解
"""
@RunnableLambda
def my_node(state: dict, config: dict):
    # 方式1：直接从config获取
    # todo: 注意这种获取方式，拿不到值, 返回 None
    # todo: langgraph会自动添加configurable字段进行包裹
    tenant1 = config.get("tenant_id")
    print("tenant1_id", tenant1)

    # 方式2：从configurable获取（兼容所有方式）
    tenant2 = config.get("configurable", {}).get("tenant_id")
    print("tenant2_id", tenant2)

    # 推荐：兼容性最好的写法
    configurable = config.get("configurable", {})
    tenant_id = configurable.get("tenant_id") or config.get("tenant_id")
    user_id = configurable.get("user_id") or config.get("user_id")
    print("tenant3_id", tenant_id)
    print("user3_id", user_id)

    return state

class State(dict):
    messages: list


graph = StateGraph(State)
graph.add_node("process", my_node)
graph.set_entry_point("process")
graph.add_edge("process", END)

# 验证
app = graph.compile()
result = app.invoke({"messages": []}, config=config1)  # ✅ 都可以
result = app.invoke({"messages": []}, config=config2)  # ✅ 都可以
result = app.invoke({"messages": []}, config=config3)  # ✅ 都可以