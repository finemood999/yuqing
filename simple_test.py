from app import create_app
from app.services.ai_engine import AIEngineService

# 创建应用实例
app = create_app()

# 在应用上下文中执行API调用测试
with app.app_context():
    # 简单测试API调用
    print("测试AI引擎API调用：")
    try:
        test_messages = [{"role": "user", "content": "你好"}]
        response = AIEngineService.call_engine(1, test_messages, temperature=0.7, max_tokens=100)
        print(f"完整API响应：{response}")
    except Exception as e:
        print(f"错误信息：{str(e)}")
        import traceback
        traceback.print_exc()
