from app import create_app, db
from app.models import AIEngine

# 创建应用实例
app = create_app()

with app.app_context():
    print("=== AI引擎CRUD测试 ===")
    
    # 测试添加AI引擎
    print("\n1. 添加AI引擎：")
    new_engine = AIEngine(
        name="测试引擎",
        api_url="https://api.example.com/v1",
        api_key="test_api_key",
        model_name="test_model",
        description="这是一个测试引擎",
        status=True
    )
    db.session.add(new_engine)
    db.session.commit()
    print(f"添加成功！ID: {new_engine.id}")
    
    # 测试查询AI引擎
    print("\n2. 查询AI引擎：")
    engine = AIEngine.query.get(new_engine.id)
    if engine:
        print(f"查询成功！名称：{engine.name}，模型：{engine.model_name}")
    
    # 测试更新AI引擎
    print("\n3. 更新AI引擎：")
    engine.description = "更新后的测试引擎"
    engine.status = False
    db.session.commit()
    updated_engine = AIEngine.query.get(new_engine.id)
    print(f"更新成功！描述：{updated_engine.description}，状态：{updated_engine.status}")
    
    # 测试查询所有AI引擎
    print("\n4. 查询所有AI引擎：")
    all_engines = AIEngine.query.all()
    print(f"当前共有{len(all_engines)}个AI引擎：")
    for e in all_engines:
        print(f"  - ID: {e.id}，名称：{e.name}，模型：{e.model_name}")
    
    # 测试删除AI引擎
    print("\n5. 删除AI引擎：")
    db.session.delete(updated_engine)
    db.session.commit()
    deleted_engine = AIEngine.query.get(new_engine.id)
    if not deleted_engine:
        print("删除成功！")
    
    print("\n=== 测试完成 ===")