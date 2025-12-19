import sqlite3
import os

def create_extended_database():
    """创建扩展的数据库和表结构（包含成绩管理）"""
    # 如果数据库已存在，不删除，只添加新表
    conn = sqlite3.connect('student_management.db')
    cursor = conn.cursor()
    
    # 创建课程信息表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            course_id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_code VARCHAR(20) UNIQUE NOT NULL,
            course_name VARCHAR(100) NOT NULL,
            credit INTEGER DEFAULT 1,
            course_type VARCHAR(20) DEFAULT '必修',
            description TEXT,
            teacher VARCHAR(100),
            classroom VARCHAR(100),
            schedule VARCHAR(200),
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # 创建成绩信息表
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS scores (
            score_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            score DECIMAL(5,2),
            semester VARCHAR(20),
            academic_year VARCHAR(10),
            exam_type VARCHAR(20) DEFAULT '期末考试',
            remarks TEXT,
            create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            update_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(student_id),
            FOREIGN KEY (course_id) REFERENCES courses(course_id),
            UNIQUE(student_id, course_id, semester, academic_year, exam_type)
        )
    ''')
    
    # 创建成绩等级表（用于统计分析）
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS grade_levels (
            level_id INTEGER PRIMARY KEY AUTOINCREMENT,
            level_name VARCHAR(10) NOT NULL,
            min_score DECIMAL(5,2) NOT NULL,
            max_score DECIMAL(5,2) NOT NULL,
            gpa DECIMAL(3,2) NOT NULL,
            description TEXT
        )
    ''')
    
    # 插入默认成绩等级
    cursor.execute('DELETE FROM grade_levels')
    grade_levels = [
        ('A+', 95, 100, 4.0, '优秀'),
        ('A', 90, 94.99, 4.0, '优秀'),
        ('A-', 85, 89.99, 3.7, '良好'),
        ('B+', 82, 84.99, 3.3, '良好'),
        ('B', 78, 81.99, 3.0, '中等'),
        ('B-', 75, 77.99, 2.7, '中等'),
        ('C+', 72, 74.99, 2.3, '及格'),
        ('C', 68, 71.99, 2.0, '及格'),
        ('C-', 65, 67.99, 1.7, '及格'),
        ('D', 60, 64.99, 1.0, '及格'),
        ('F', 0, 59.99, 0.0, '不及格')
    ]
    
    cursor.executemany('''
        INSERT INTO grade_levels (level_name, min_score, max_score, gpa, description)
        VALUES (?, ?, ?, ?, ?)
    ''', grade_levels)
    
    # 创建示例课程数据
    cursor.execute('SELECT COUNT(*) FROM courses')
    course_count = cursor.fetchone()[0]
    
    if course_count == 0:
        sample_courses = [
            ('CS101', '计算机科学导论', 3, '必修', '计算机科学基础课程', '张教授', 'A101教室', '周一、周三 8:00-9:40'),
            ('CS102', '数据结构', 4, '必修', '数据结构与算法基础', '李教授', 'B203教室', '周二、周四 10:00-11:40'),
            ('CS103', '程序设计', 3, '必修', '程序设计基础与实践', '王副教授', 'C305实验室', '周五 14:00-17:00'),
            ('MATH101', '高等数学', 4, '必修', '微积分基础', '刘教授', 'E102教室', '周二、周四 8:00-9:40'),
            ('MATH102', '线性代数', 3, '必修', '线性代数基础', '陈教授', 'F301教室', '周一、周三 10:00-11:40'),
            ('ENG101', '大学英语', 2, '必修', '英语听说读写', '赵老师', 'G201语音室', '周二、周四 14:00-15:40'),
            ('PE101', '体育', 1, '必修', '体育与健康', '孙教练', '体育馆', '周五 16:00-17:40'),
            ('CS201', '数据库原理', 3, '选修', '数据库系统原理与应用', '周副教授', 'D402教室', '周三、周五 14:00-15:40'),
            ('CS202', '软件工程', 3, '选修', '软件开发方法论', '吴教授', 'A301教室', '周一、周四 10:00-11:40'),
            ('CS203', '人工智能', 3, '选修', '人工智能基础', '郑教授', 'B503实验室', '周二、周五 14:00-15:40')
        ]
        
        cursor.executemany('''
            INSERT INTO courses (course_code, course_name, credit, course_type, description, teacher, classroom, schedule)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', sample_courses)
    
    # 提交更改
    conn.commit()
    conn.close()
    print("扩展数据库创建成功！")
    print("新增表：courses, scores, grade_levels")
    print("示例课程数据已插入")

def check_database():
    """检查数据库结构"""
    conn = sqlite3.connect('student_management.db')
    cursor = conn.cursor()
    
    # 检查表
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    print("\n当前数据库表结构：")
    for table in tables:
        print(f"  📋 {table}")
        cursor.execute(f"PRAGMA table_info({table})")
        columns = cursor.fetchall()
        for col in columns:
            print(f"    - {col[1]} ({col[2]})")
        print()
    
    conn.close()

if __name__ == "__main__":
    create_extended_database()
    check_database()