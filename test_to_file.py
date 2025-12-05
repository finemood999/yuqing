from app import create_app
from app.services.ai_engine import AIEngineService
import json

# 创建应用实例
app = create_app()

# 在应用上下文中执行API调用测试
with app.app_context():
    # 简单测试API调用
    print("测试AI引擎API调用并将结果输出到文件...")
    try:
        test_messages = [{"role": "user", "content": "你好"}]
        response = AIEngineService.call_engine(1, test_messages, temperature=0.7, max_tokens=100)
        
        # 将结果写入文件
        with open('api_response.json', 'w', encoding='utf-8') as f:
            json.dump(response, f, ensure_ascii=False, indent=2)
        
        print("API调用结果已写入 api_response.json 文件")
        print(f"调用状态: {'成功' if response.get('success') else '失败'}")
        
        # 如果失败，直接打印错误信息
        if not response.get('success'):
            print(f"错误信息: {response.get('error')}")
            if 'details' in response:
                print(f"错误详情: {response['details']}")
                
    except Exception as e:
        print(f"测试过程中发生错误: {str(e)}")
        import traceback
        traceback.print_exc()
