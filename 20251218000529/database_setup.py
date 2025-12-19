import sqlite3
import os

def create_database():
    """创建数据库和表结构"""
    # 如果数据库已存在，删除它
    if os.path.exists('student_management.db'):
        os.remove('student_management.db')
    
    conn = sqlite3.connect('student_management.db')
    cursor = conn.cursor()
    
    # 创建用户信息表
    cursor.execute('''
        CREATE TABLE users (
            user_id INTEGER PRIMARY KEY AUTOINCREMENT,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(100) NOT NULL,
            email VARCHAR(100),
            phone VARCHAR(20),
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建学生信息表
    cursor.execute('''
        CREATE TABLE students (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            student_number VARCHAR(20) UNIQUE NOT NULL,
            name VARCHAR(50) NOT NULL,
            gender VARCHAR(10),
            birthday DATE,
            major VARCHAR(100),
            grade VARCHAR(20),
            class_name VARCHAR(20),
            address TEXT,
            photo_url VARCHAR(255),
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    ''')
    
    # 提交更改
    conn.commit()
    conn.close()
    print("数据库创建成功！")

if __name__ == "__main__":
    create_database()