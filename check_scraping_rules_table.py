#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
检查scraping_rules表是否存在
"""

import os
import sqlite3

def check_scraping_rules_table(db_path):
    """检查scraping_rules表是否存在"""
    if not os.path.exists(db_path):
        print(f"错误：数据库文件不存在: {db_path}")
        return False
    
    print(f"正在检查数据库文件: {db_path}")
    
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
        
        # 检查scraping_rules表是否存在
        if 'scraping_rules' in tables:
            print("\n✓ scraping_rules表已存在")
            
            # 显示表结构
            print("\nscraping_rules表的列结构:")
            cursor.execute("PRAGMA table_info(scraping_rules);")
            columns = cursor.fetchall()
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
            
            return True
        else:
            print("\n✗ scraping_rules表不存在")
            return False
            
    finally:
        # 关闭连接
        cursor.close()
        conn.close()


if __name__ == '__main__':
    db_path = os.path.join(
        os.path.abspath(os.path.dirname(__file__)),
        'data_dev.sqlite'
    )
    
    check_scraping_rules_table(db_path)
