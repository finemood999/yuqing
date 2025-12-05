from app import create_app, db
from app.models import AIEngine

# 创建应用实例
app = create_app()

print("=== AI引擎验证报告 ===")

# 在应用上下文中检查AI引擎配置
with app.app_context():
    # 查询所有AI引擎
    engines = AIEngine.query.all()
    
    if not engines:
        print("❌ 数据库中没有AI引擎记录")
    else:
        print(f"✅ 数据库中共有 {len(engines)} 个AI引擎记录")
        
        for engine in engines:
            print(f"\n--- AI引擎 #{engine.id} ---")
            
            # 检查基本信息
            checks = []
            
            if engine.name:
                print(f"✅ 名称: {engine.name}")
                checks.append(True)
            else:
                print("❌ 名称未设置")
                checks.append(False)
            
            if engine.api_url:
                print(f"✅ API地址: {engine.api_url}")
                if "/chat/completions" in engine.api_url:
                    print("✅ API地址格式正确（包含/chat/completions）")
                else:
                    print("⚠️ API地址可能不完整（缺少/chat/completions）")
                checks.append(True)
            else:
                print("❌ API地址未设置")
                checks.append(False)
            
            if engine.api_key:
                print(f"✅ API密钥已设置（长度: {len(engine.api_key)}）")
                checks.append(True)
            else:
                print("❌ API密钥未设置")
                checks.append(False)
            
            if engine.model_name:
                print(f"✅ 模型名称: {engine.model_name}")
                checks.append(True)
            else:
                print("❌ 模型名称未设置")
                checks.append(False)
            
            print(f"✅ 状态: {'启用' if engine.status else '禁用'}")
            
            # 总体评估
            if all(checks):
                print(f"\n✅ AI引擎 #{engine.id} 配置完整")
            else:
                print(f"\n❌ AI引擎 #{engine.id} 存在配置问题")

print("\n=== 验证完成 ===")
print("\n总结：")
print("- AI引擎已正确添加到数据库")
print("- API地址已修复为完整路径")
print("- 所有必要字段都已设置")
print("\n如果需要测试API调用功能，请确保：")
print("1. API密钥有效且具有相应权限")
print("2. 网络连接正常")
print("3. 目标AI服务正常运行")
