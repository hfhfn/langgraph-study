"""
=============================================================================
LangGraph 人工介入（Human-in-the-loop）方式汇总
=============================================================================

一、interrupt() + Command(resume=)                【节点内部暂停，等待人工决策】
-----------------------------------------------------------------------------
原理：
    在节点内部调用 interrupt(value) 暂停图执行，将信息传递给外部。
    外部人工决策后，通过 Command(resume=decision) 恢复执行。
    interrupt() 的返回值就是 Command(resume=...) 中传入的值。

特点：
    - 可在节点内任意位置暂停
    - 可将任意信息传递给外部（如待审批内容）
    - 恢复时可将决策结果传回节点
    - 适合：等人做出决定后再继续执行

用法：
    # 节点内部
    def approval_node(state):
        decision = interrupt({"message": "是否批准?", "task": state["task"]})
        if decision == "approve":
            return Command(update={"approved": True}, goto="execute_node")
        else:
            return Command(update={"approved": False}, goto="reject_node")

    # 第一次运行（在 interrupt 处暂停）
    graph.stream(input, config)

    # 人工介入后恢复
    graph.stream(Command(resume="approve"), config)

注意：必须配置 checkpointer，否则 interrupt 无法保存暂停状态。


二、interrupt_before / interrupt_after            【编译期声明，在节点边界暂停】
-----------------------------------------------------------------------------
原理：
    在 compile() 时声明在哪些节点前/后自动暂停，无需修改节点内部代码。
    暂停后人工查看或修改状态，传入 None 继续执行。

特点：
    - 节点本身不感知暂停，无侵入
    - 不能将信息从暂停点传回节点
    - 常配合 update_state() 修改状态后再继续
    - 适合：让人审查或修正状态后继续

用法：
    graph = builder.compile(
        checkpointer=checkpointer,
        interrupt_before=["node_a"],   # 进入节点前暂停
        interrupt_after=["node_b"],    # 节点执行完后暂停
    )

    # 第一次运行（在声明的节点处暂停）
    graph.stream(input, config)

    # 人工审查后继续（不需要传任何值）
    graph.stream(None, config)


三、update_state()                                【任意时刻直接修改图状态】
-----------------------------------------------------------------------------
原理：
    不依赖暂停机制，随时可以向图的状态中注入或修改数据。
    通常配合 interrupt_before/after 使用：暂停后修改状态，再继续执行。
    as_node 参数指定以哪个节点的身份写入，影响图对下一步的路由判断。

特点：
    - 可在图暂停期间任意修改状态
    - as_node 决定图认为"是谁做了这次更新"，从而影响后续路由
    - 适合：人工纠正错误状态、注入外部数据

用法：
    # 暂停后修改状态
    graph.update_state(
        config,
        {"task": "修改后的任务", "approved": True},
        as_node="approval_node",   # 以该节点身份写入
    )

    # 继续执行
    graph.stream(None, config)


四、时间旅行（get_state_history + 回放）          【回滚到历史检查点重新执行】
-----------------------------------------------------------------------------
原理：
    通过 get_state_history() 获取所有历史检查点，选择某个过去的状态，
    以该检查点的 config 作为起点重新执行图，实现"撤销后重来"。

特点：
    - 不是实时暂停，而是事后回溯
    - 可以从任意历史节点重新分叉执行
    - 原有执行记录不会被删除，形成分支
    - 适合：发现某步输出有误，回滚后用新输入重跑

用法：
    # 获取所有历史快照
    history = list(graph.get_state_history(config))
    for snapshot in history:
        print(snapshot.config, snapshot.next, snapshot.values)

    # 选择某个历史检查点重新执行
    past_config = history[2].config
    graph.stream({"task": "新的输入"}, past_config)


=============================================================================
对比总结
=============================================================================

    方式                        暂停位置        能传值给节点    能修改状态    适合场景
    -----------------------------------------------------------------------
    interrupt() + Command       节点内任意位置      ✅              ✅        等人做决定后继续
    interrupt_before/after      节点边界            ❌              需配合     让人审查/修改状态
    update_state()              任意时刻            —               ✅        直接注入状态变更
    时间旅行                    —                   ✅              ✅        回滚历史检查点重跑

注意事项：
    1. 以上所有方式都依赖 checkpointer，必须在 compile() 时配置。
    2. thread_id 标识一次任务上下文，同一 thread_id 的多次调用共享状态。
    3. 实际项目中多种方式可以组合使用，例如：
       interrupt_before 暂停 → update_state 修改 → stream(None) 继续
       发现问题 → 时间旅行回滚 → 用新输入重跑

=============================================================================
"""
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import InMemorySaver
from typing import TypedDict
from 把graph画成mermaid图 import output_pic_graph


class State(TypedDict):
    task: str
    approved: bool
    result: str


def prepare_node(state: State) -> State:
    print(f"\n📋 准备任务: {state['task']}")
    return {}


def human_approval_node(state: State) -> Command:
    decision = interrupt({
        "message": "是否批准以下任务?",
        "task": state["task"],
    })

    if decision == "approve":
        return Command(update={"approved": True}, goto="execute_node")
    else:
        return Command(update={"approved": False}, goto="reject_node")


def execute_node(state: State) -> State:
    print("✅ 任务已批准，开始执行...")
    # state["result"] = f"任务 [{state['task']}] 执行完成"
    # return state
    return {"result": f"任务 [{state['task']}] 执行完成"}


def reject_node(state: State) -> State:
    print("❌ 任务被拒绝")
    return {"result": f"任务 [{state['task']}] 已拒绝"}


builder = StateGraph(State)
# builder.add_node("prepare_node", prepare_node)
builder.add_node(prepare_node.__name__, prepare_node)
builder.add_node("human_approval_node", human_approval_node)
builder.add_node("execute_node", execute_node)
builder.add_node("reject_node", reject_node)

# builder.add_edge(START, "prepare_node")
builder.add_edge(START, prepare_node.__name__)
builder.add_edge(prepare_node.__name__, "human_approval_node")
builder.add_edge("execute_node", END)
builder.add_edge("reject_node", END)

checkpointer = InMemorySaver()
graph = builder.compile(checkpointer=checkpointer)


def run():
    config = {"configurable": {"thread_id": "thread-001"}}

    # 获取任务输入
    task = input("请输入任务描述: ").strip()
    if not task:
        print("任务描述不能为空")
        return

    # 第一次运行，到 interrupt 处暂停
    # graph.invoke({"task": task, "approved": False, "result": ""}, config)
    for chunk in graph.stream(
            {"task": task, "approved": False, "result": ""},
            config,
    ):
        print(chunk)  # todo: 流式输出可以打印每个节点的输出(格式: {节点名称: 节点return输出的dict})
        pass  # 内部节点输出已通过 print 展示

    # 检查是否确实暂停在 interrupt
    snapshot = graph.get_state(config)
    if not snapshot.interrupts:
        print("图已执行完毕，未触发审批")
        return

    # 展示中断信息
    interrupt_value = snapshot.interrupts[0].value
    print(f"\n⚠️  {interrupt_value['message']}")
    print(f"   任务: {interrupt_value['task']}")

    # 等待人工输入
    while True:
        decision = input("\n请输入决定 (approve/reject): ").strip().lower()
        if decision in ("approve", "reject"):
            break
        print("请输入 approve 或 reject")

    # 恢复图执行
    print("\n▶️  继续执行...")
    # graph.invoke(Command(resume=decision), config)
    for chunk in graph.stream(Command(resume=decision), config):
        print(chunk)
        pass

    # 输出最终结果
    final_state = graph.get_state(config)
    print(f"\n📌 最终结果: {final_state.values['result']}")


if __name__ == "__main__":
    run()
    output_pic_graph(graph, "测试人工介入.png")

"""
运行效果：

请输入任务描述: 删除生产数据库

📋 准备任务: 删除生产数据库

⚠️  是否批准以下任务?
   任务: 删除生产数据库

请输入决定 (approve/reject): approve

▶️  继续执行...
✅ 任务已批准，开始执行...

📌 最终结果: 任务 [删除生产数据库] 执行完成
"""
