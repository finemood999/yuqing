from app import create_app, db
from app.models import AIEngine
from app.services.ai_engine import AIEngineService

# 创建应用实例
app = create_app()

# 所有测试操作都需要在应用上下文中执行
with app.app_context():
    # 测试获取AI引擎列表
    print("测试获取AI引擎列表：")
    engines = AIEngineService.get_all_engines()
    for engine in engines:
        print(f"- {engine.name} (ID: {engine.id})")

    # 测试根据ID获取AI引擎
    print("\n测试根据ID获取AI引擎：")
    engine_id = 1
    engine = AIEngineService.get_engine_by_id(engine_id)
    if engine:
        print(f"成功获取AI引擎：{engine.name} (ID: {engine.id})")
    else:
        print(f"未找到ID为{engine_id}的AI引擎")

    # 测试调用AI引擎
    print("\n测试调用AI引擎：")
    try:
        # 准备测试数据
        test_messages = [
            {"role": "user", "content": "你好，能介绍一下自己吗？"}
        ]
        
        # 调用引擎服务
        response = AIEngineService.call_engine(engine_id, test_messages, temperature=0.7, max_tokens=1000)
        print(f"API调用结果：{response}")
        if response.get("success"):
            print(f"成功！回复内容：{response['content']}")
        else:
            print(f"失败！错误信息：{response.get('error')}")
            if 'details' in response:
                print(f"错误详情：{response['details']}")

    except Exception as e:
        print(f"测试过程中发生错误：{str(e)}")
        import traceback
        traceback.print_exc()
