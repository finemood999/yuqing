from app import create_app, db
from app.models import AIEngine

# 创建应用实例
app = create_app()

# 在应用上下文中检查AI引擎配置
with app.app_context():
    print("检查AI引擎配置：")
    
    # 查询所有AI引擎
    engines = AIEngine.query.all()
    
    if not engines:
        print("数据库中没有AI引擎记录")
    else:
        for engine in engines:
            print(f"\nAI引擎ID: {engine.id}")
            print(f"名称: {engine.name}")
            print(f"API地址: {engine.api_url}")
            print(f"模型名称: {engine.model_name}")
            print(f"状态: {'启用' if engine.status else '禁用'}")
            print(f"API密钥长度: {len(engine.api_key) if engine.api_key else 0} 字符")
            print(f"描述: {engine.description}")
        
        # 检查API地址格式是否正确
        for engine in engines:
            if engine.api_url and "/chat/completions" not in engine.api_url:
                print(f"\n警告：AI引擎 '{engine.name}' 的API地址可能不完整，缺少 '/chat/completions' 路径")
            else:
                print(f"\nAI引擎 '{engine.name}' 的API地址格式正确")

print("\n配置检查完成！")
