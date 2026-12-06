import sys

sys.path.insert(0, ".")

from assistant import SmartAssistant


def test_basic_chat():
    """测试基本对话"""
    assistant = SmartAssistant()

    response = assistant.chat("你好")
    assert response, "应该有回复"
    print("✅ 基本对话测试通过")


def test_knowledge_qa():
    """测试知识问答"""
    assistant = SmartAssistant()

    response = assistant.chat("什么是Python？")
    assert response, "应该有回复"
    assert "python" in response.lower() or "编程" in response.lower()
    print("✅ 知识问答测试通过")


def test_tool_usage():
    """测试工具调用"""
    assistant = SmartAssistant()

    response = assistant.chat("计算 123 + 456")
    assert response, "应该有回复"
    assert "579" in response or assistant.state["tool_call_count"] > 0
    print("✅ 工具调用测试通过")


def test_time_query():
    """测试时间查询"""
    assistant = SmartAssistant()

    response = assistant.chat("现在几点了？")
    assert response, "应该有回复"
    assert assistant.state["tool_call_count"] > 0
    print("✅ 时间查询测试通过")


def test_multi_turn():
    """测试多轮对话"""
    assistant = SmartAssistant()

    assistant.chat("我叫小明")
    response = assistant.chat("我叫什么名字？")

    assert "小明" in response
    print("✅ 多轮对话测试通过")


def test_complex_analysis():
    """测试复杂分析"""
    assistant = SmartAssistant()

    response = assistant.chat("请详细解释什么是机器学习，包括它的应用场景")
    assert response, "应该有回复"
    assert len(response) > 100
    print("✅ 复杂分析测试通过")


def test_error_handling():
    """测试错误处理"""
    assistant = SmartAssistant()

    response = assistant.chat("")
    assert response
    print("✅ 错误处理测试通过")


def test_clear_history():
    """测试清除历史"""
    assistant = SmartAssistant()

    assistant.chat("记住数字123")
    assistant.clear_history()

    assert len(assistant.get_history()) == 0
    print("✅ 清除历史测试通过")


def run_all_tests():
    """运行所有测试"""
    print("=" * 50)
    print("运行智能问答助手测试")
    print("=" * 50)

    tests = [
        ("基本对话", test_basic_chat),
        ("知识问答", test_knowledge_qa),
        ("工具调用", test_tool_usage),
        ("时间查询", test_time_query),
        ("多轮对话", test_multi_turn),
        ("复杂分析", test_complex_analysis),
        ("错误处理", test_error_handling),
        ("清除历史", test_clear_history),
    ]

    passed = 0
    failed = 0

    for name, test_func in tests:
        try:
            print(f"\n🧪 测试: {name}")
            test_func()
            passed += 1
        except Exception as e:
            print(f"❌ 失败: {e}")
            failed += 1

    print("\n" + "=" * 50)
    print(f"测试结果: ✅ {passed} 通过, ❌ {failed} 失败")
    print("=" * 50)


if __name__ == "__main__":
    run_all_tests()
