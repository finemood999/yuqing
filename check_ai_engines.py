from app import create_app, db
from app.models import AIEngine

# 创建应用实例
app = create_app()

# 在应用上下文中运行
with app.app_context():
    # 查询所有AI引擎
    ai_engines = AIEngine.query.all()
    
    print("AI引擎列表：")
    print("-" * 80)
    
    if len(ai_engines) == 0:
        print("数据库中没有找到任何AI引擎")
    else:
        for engine in ai_engines:
            print(f"ID: {engine.id}")
            print(f"名称: {engine.name}")
            print(f"API地址: {engine.api_url}")
            print(f"API密钥: {engine.api_key}")
            print(f"模型名称: {engine.model_name}")
            print(f"描述: {engine.description}")
            print(f"状态: {'启用' if engine.status else '禁用'}")
            print(f"创建时间: {engine.created_at}")
            print(f"更新时间: {engine.updated_at}")
            print("-" * 80)
    
    # 检查数据库表结构
    print("\n数据库表结构：")
    print("-" * 80)
    from sqlalchemy import inspect
    inspector = inspect(db.engine)
    
    # 检查ai_engines表是否存在
    if 'ai_engines' in inspector.get_table_names():
        print("ai_engines表存在")
        columns = inspector.get_columns('ai_engines')
        print("表字段：")
        for column in columns:
            print(f"  {column['name']}: {column['type']} (nullable: {column['nullable']})")
    else:
        print("ai_engines表不存在")
