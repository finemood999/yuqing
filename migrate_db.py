from app import create_app
from flask_migrate import upgrade

# 创建应用实例
app = create_app()

# 在应用上下文中执行数据库迁移
with app.app_context():
    # 执行数据库迁移
    print('正在执行数据库迁移...')
    upgrade()
    print('数据库迁移完成！')