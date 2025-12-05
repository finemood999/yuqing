from app import create_app, db
from app.models import AIEngine

# 创建应用实例
app = create_app()

with app.app_context():
    # 检查AIEngine表是否存在
    if hasattr(db.Model, '__table__') and AIEngine.__table__ in db.metadata.tables.values():
        print("AIEngine表已存在！")
        
        # 获取所有AI引擎记录
        engines = AIEngine.query.all()
        if engines:
            print(f"当前有{len(engines)}个AI引擎记录：")
            for engine in engines:
                print(f"  - {engine.name} ({engine.model_name})")
        else:
            print("当前没有AI引擎记录。")
    else:
        print("AIEngine表不存在！")
        
        # 尝试创建表
        print("正在创建AIEngine表...")
        db.create_all()
        print("表创建完成！")