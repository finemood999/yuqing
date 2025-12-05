#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
创建用户数据仓库数据库文件
用于生成包含完整表结构的SQLite数据库文件
"""

import os
import sys
from flask import Flask

# 添加项目根目录到Python路径
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app import create_app, db
from app.models.models import (
    Role, User, Topic, DataWarehouse, Keyword,
    TopicKeyword, CollectionTemp, Setting, AIEngine
)


def create_user_warehouse_db():
    """
    创建用户数据仓库数据库文件
    """
    # 配置应用使用新的数据库文件
    app = create_app('development')
    
    # 创建新的数据库文件路径
    new_db_path = os.path.join(
        os.path.abspath(os.path.dirname(__file__)),
        'user_warehouse.sqlite'
    )
    
    # 修改数据库连接URL
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{new_db_path}'
    
    print(f"正在创建数据库文件: {new_db_path}")
    
    with app.app_context():
        # 创建所有表结构
        db.create_all()
        print("数据库表结构创建完成！")
        
        # 创建默认角色
        admin_role = Role.query.filter_by(id=1).first()
        if not admin_role:
            admin_role = Role(
                id=1,
                name='admin',
                description='系统管理员'
            )
            db.session.add(admin_role)
        
        user_role = Role.query.filter_by(id=2).first()
        if not user_role:
            user_role = Role(
                id=2,
                name='user',
                description='普通用户'
            )
            db.session.add(user_role)
        
        db.session.commit()
        print("默认角色创建完成！")
        
        # 打印创建的表列表
        print("\n创建的表结构:")
        for table in db.metadata.tables.keys():
            print(f"  - {table}")
    
    print(f"\n数据库文件创建成功: {new_db_path}")
    print("您可以手动将此文件导入到SQLite数据库工具中查看和使用。")
    
    return new_db_path


if __name__ == '__main__':
    create_user_warehouse_db()
