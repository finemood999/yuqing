#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
验证数据库结构
检查创建的数据库文件是否包含完整的表结构
"""

import os
import sqlite3


def verify_db_structure(db_path):
    """
    验证数据库结构
    """
    if not os.path.exists(db_path):
        print(f"错误：数据库文件不存在: {db_path}")
        return False
    
    print(f"正在验证数据库文件: {db_path}")
    
    # 连接数据库
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # 获取所有表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;")
        tables = [table[0] for table in cursor.fetchall()]
        
        print("\n数据库包含的表:")
        for table in tables:
            print(f"  - {table}")
        
        # 检查必要的表是否存在
        required_tables = [
            'roles', 'user', 'topic', 'data_warehouse', 
            'keyword', 'topic_keyword', 'collection_temp', 
            'settings', 'ai_engines'
        ]
        
        missing_tables = [table for table in required_tables if table not in tables]
        
        if missing_tables:
            print(f"\n警告：缺少以下必要的表: {missing_tables}")
            return False
        else:
            print("\n✓ 所有必要的表都已存在")
        
        # 检查关键表的列结构
        key_tables = ['data_warehouse', 'collection_temp']
        
        for table in key_tables:
            print(f"\n{table} 表的列结构:")
            cursor.execute(f"PRAGMA table_info({table});")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
        
        print("\n✓ 数据库结构验证完成！")
        return True
        
    finally:
        # 关闭连接
        cursor.close()
        conn.close()


if __name__ == '__main__':
    db_path = os.path.join(
        os.path.abspath(os.path.dirname(__file__)),
        'user_warehouse.sqlite'
    )
    
    verify_db_structure(db_path)
