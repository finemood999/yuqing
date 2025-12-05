from app import create_app, db
from app.models import AIEngine

# 创建应用实例
app = create_app()

# 在应用上下文中运行
with app.app_context():
    # 获取ID为1的AI引擎
    engine = AIEngine.query.get(1)
    
    if engine:
        print("当前AI引擎信息：")
        print(f"名称: {engine.name}")
        print(f"当前API地址: {engine.api_url}")
        
        # 修复API地址，添加完整的接口路径
        new_api_url = "https://api.siliconflow.cn/v1/chat/completions"
        engine.api_url = new_api_url
        
        # 提交更改到数据库
        db.session.commit()
        
        print(f"已更新API地址为: {new_api_url}")
        print("AI引擎API地址修复完成！")
    else:
        print("未找到ID为1的AI引擎")
