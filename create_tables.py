from app import create_app, db
from app.models.models import AIEngine, User, Role, Setting, Topic, Keyword, DataWarehouse, CollectionTemp, ScrapingRule

# 创建应用实例
app = create_app()

# 在应用上下文中创建表
with app.app_context():
    print('正在创建数据库表...')
    db.create_all()
    print('数据库表创建完成！')
    
    # 检查scraping_rules表是否创建成功
    if hasattr(ScrapingRule, '__table__'):
        print('scraping_rules表创建成功！')
    else:
        print('scraping_rules表创建失败！')