import sqlite3
import hashlib
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name='student_management.db'):
        self.db_name = db_name
    
    def get_connection(self):
        """获取数据库连接"""
        return sqlite3.connect(self.db_name)
    
    def hash_password(self, password):
        """对密码进行哈希处理"""
        return hashlib.md5(password.encode()).hexdigest()
    
    # ==================== 用户管理方法 ====================
    
    def create_user(self, username, password, email=None, phone=None):
        """创建用户"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            hashed_password = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password, email, phone)
                VALUES (?, ?, ?, ?)
            ''', (username, hashed_password, email, phone))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_user(self, user_id=None, username=None):
        """获取用户信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if user_id:
            cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        elif username:
            cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        else:
            conn.close()
            return None
            
        result = cursor.fetchone()
        conn.close()
        return result
    
    def update_user(self, user_id, username=None, email=None, phone=None):
        """更新用户信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        if username:
            updates.append('username = ?')
            params.append(username)
        if email:
            updates.append('email = ?')
            params.append(email)
        if phone:
            updates.append('phone = ?')
            params.append(phone)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE users SET {', '.join(updates)} WHERE user_id = ?"
            params.append(user_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_user(self, user_id):
        """删除用户"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 先删除关联的学生信息
        cursor.execute('DELETE FROM students WHERE user_id = ?', (user_id,))
        cursor.execute('DELETE FROM users WHERE user_id = ?', (user_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def get_all_users(self):
        """获取所有用户"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users ORDER BY create_time DESC')
        results = cursor.fetchall()
        conn.close()
        return results
    
    # ==================== 课程管理方法 ====================
    
    def create_course(self, course_code, course_name, credit=1, course_type='必修', description=None, 
                     teacher=None, classroom=None, schedule=None):
        """创建课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO courses (course_code, course_name, credit, course_type, description, teacher, classroom, schedule)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (course_code, course_name, credit, course_type, description, teacher, classroom, schedule))
            conn.commit()
            course_id = cursor.lastrowid
            conn.close()
            return course_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_course(self, course_id=None, course_code=None):
        """获取课程信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if course_id:
            cursor.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        elif course_code:
            cursor.execute('SELECT * FROM courses WHERE course_code = ?', (course_code,))
        else:
            conn.close()
            return None
            
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_all_courses(self):
        """获取所有课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM courses ORDER BY course_code')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_course_details(self, course_id):
        """获取课程详细信息，包括学生成绩"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取课程基本信息
        cursor.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        course = cursor.fetchone()
        
        if not course:
            conn.close()
            return None
            
        # 获取该课程的学生成绩
        cursor.execute('''
            SELECT s.student_id, s.student_number, s.name, s.class_name, s.gender, s.address,
                   sc.score, sc.semester, sc.academic_year, sc.exam_type, sc.remarks, sc.create_time
            FROM students s
            LEFT JOIN scores sc ON s.student_id = sc.student_id AND sc.course_id = ?
            WHERE sc.score_id IS NOT NULL
            ORDER BY s.student_number
        ''', (course_id,))
        students_with_scores = cursor.fetchall()
        
        conn.close()
        
        return {
            'course_info': course,
            'students': students_with_scores
        }
    
    def get_course_statistics(self, course_id):
        """获取课程统计信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取成绩统计
        cursor.execute('''
            SELECT 
                COUNT(*) as total_students,
                AVG(sc.score) as avg_score,
                MAX(sc.score) as max_score,
                MIN(sc.score) as min_score
            FROM scores sc
            WHERE sc.course_id = ?
        ''', (course_id,))
        basic_stats = cursor.fetchone()
        
        # 获取等级分布
        cursor.execute('''
            SELECT 
                CASE 
                    WHEN sc.score >= 90 THEN '优秀(90-100)'
                    WHEN sc.score >= 80 THEN '良好(80-89)'
                    WHEN sc.score >= 70 THEN '中等(70-79)'
                    WHEN sc.score >= 60 THEN '及格(60-69)'
                    ELSE '不及格(<60)'
                END as grade_level,
                COUNT(*) as count
            FROM scores sc
            WHERE sc.course_id = ?
            GROUP BY grade_level
            ORDER BY MIN(sc.score) DESC
        ''', (course_id,))
        grade_distribution = cursor.fetchall()
        
        conn.close()
        
        return {
            'basic_stats': basic_stats,
            'grade_distribution': grade_distribution
        }
    
    def update_course(self, course_id, **kwargs):
        """更新课程信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'course_code': 'course_code',
            'course_name': 'course_name',
            'credit': 'credit',
            'course_type': 'course_type',
            'description': 'description'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE courses SET {', '.join(updates)} WHERE course_id = ?"
            params.append(course_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_course(self, course_id):
        """删除课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 先删除相关成绩
        cursor.execute('DELETE FROM scores WHERE course_id = ?', (course_id,))
        cursor.execute('DELETE FROM courses WHERE course_id = ?', (course_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    # ==================== 成绩管理方法 ====================
    
    def create_score(self, student_id, course_id, score, semester, academic_year, 
                    exam_type='期末考试', remarks=None):
        """创建成绩记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO scores (student_id, course_id, score, semester, academic_year, exam_type, remarks)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (student_id, course_id, score, semester, academic_year, exam_type, remarks))
            conn.commit()
            score_id = cursor.lastrowid
            conn.close()
            return score_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_score(self, score_id=None, student_id=None, course_id=None):
        """获取成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if score_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.score_id = ?
            ''', (score_id,))
        elif student_id and course_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.student_id = ? AND s.course_id = ?
            ''', (student_id, course_id))
        elif student_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.student_id = ?
                ORDER BY s.academic_year DESC, s.semester DESC
            ''', (student_id,))
        elif course_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.course_id = ?
                ORDER BY s.score DESC
            ''', (course_id,))
        else:
            conn.close()
            return None
            
        if score_id:
            result = cursor.fetchone()
        else:
            result = cursor.fetchall()
            
        conn.close()
        return result
    
    def get_all_scores(self):
        """获取所有成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, st.name as student_name, st.student_number, 
                   c.course_code, c.course_name, c.credit
            FROM scores s
            JOIN students st ON s.student_id = st.student_id
            JOIN courses c ON s.course_id = c.course_id
            ORDER BY s.create_time DESC
        ''')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def update_score(self, score_id, **kwargs):
        """更新成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'score': 'score',
            'semester': 'semester',
            'academic_year': 'academic_year',
            'exam_type': 'exam_type',
            'remarks': 'remarks'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE scores SET {', '.join(updates)} WHERE score_id = ?"
            params.append(score_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_score(self, score_id):
        """删除成绩"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM scores WHERE score_id = ?', (score_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def search_scores(self, **criteria):
        """搜索成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        conditions = []
        params = []
        
        if criteria.get('student_name'):
            conditions.append('st.name LIKE ?')
            params.append(f"%{criteria['student_name']}%")
        
        if criteria.get('student_number'):
            conditions.append('st.student_number LIKE ?')
            params.append(f"%{criteria['student_number']}%")
        
        if criteria.get('course_name'):
            conditions.append('c.course_name LIKE ?')
            params.append(f"%{criteria['course_name']}%")
        
        if criteria.get('course_code'):
            conditions.append('c.course_code LIKE ?')
            params.append(f"%{criteria['course_code']}%")
        
        if criteria.get('academic_year'):
            conditions.append('s.academic_year = ?')
            params.append(criteria['academic_year'])
        
        if criteria.get('semester'):
            conditions.append('s.semester = ?')
            params.append(criteria['semester'])
        
        if criteria.get('min_score') is not None:
            conditions.append('s.score >= ?')
            params.append(criteria['min_score'])
        
        if criteria.get('max_score') is not None:
            conditions.append('s.score <= ?')
            params.append(criteria['max_score'])
        
        query = '''
            SELECT s.*, st.name as student_name, st.student_number, 
                   c.course_code, c.course_name, c.credit
            FROM scores s
            JOIN students st ON s.student_id = st.student_id
            JOIN courses c ON s.course_id = c.course_id
        '''
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        query += ' ORDER BY s.create_time DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    # ==================== 成绩统计分析方法 ====================
    
    def get_score_statistics(self, course_id=None, academic_year=None, semester=None):
        """获取成绩统计信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                COUNT(*) as total_count,
                AVG(s.score) as avg_score,
                MAX(s.score) as max_score,
                MIN(s.score) as min_score,
                COUNT(CASE WHEN s.score >= 90 THEN 1 END) as excellent_count,
                COUNT(CASE WHEN s.score >= 80 AND s.score < 90 THEN 1 END) as good_count,
                COUNT(CASE WHEN s.score >= 70 AND s.score < 80 THEN 1 END) as medium_count,
                COUNT(CASE WHEN s.score >= 60 AND s.score < 70 THEN 1 END) as pass_count,
                COUNT(CASE WHEN s.score < 60 THEN 1 END) as fail_count
            FROM scores s
            JOIN courses c ON s.course_id = c.course_id
        '''
        
        params = []
        conditions = []
        
        if course_id:
            conditions.append('s.course_id = ?')
            params.append(course_id)
        
        if academic_year:
            conditions.append('s.academic_year = ?')
            params.append(academic_year)
        
        if semester:
            conditions.append('s.semester = ?')
            params.append(semester)
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_grade_distribution(self, course_id=None, academic_year=None, semester=None):
        """获取成绩等级分布"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                gl.level_name,
                gl.min_score,
                gl.max_score,
                COUNT(s.score_id) as count
            FROM grade_levels gl
            LEFT JOIN scores s ON s.score >= gl.min_score AND s.score <= gl.max_score
        '''
        
        params = []
        conditions = []
        
        if course_id:
            conditions.append('s.course_id = ?')
            params.append(course_id)
        
        if academic_year:
            conditions.append('s.academic_year = ?')
            params.append(academic_year)
        
        if semester:
            conditions.append('s.semester = ?')
            params.append(semester)
        
        if conditions:
            query += ' JOIN courses c ON s.course_id = c.course_id WHERE ' + ' AND '.join(conditions)
        
        query += ' GROUP BY gl.level_name, gl.min_score, gl.max_score ORDER BY gl.min_score DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_student_gpa(self, student_id, academic_year=None):
        """计算学生GPA"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                AVG(gl.gpa) as gpa,
                SUM(c.credit * gl.gpa) / SUM(c.credit) as weighted_gpa,
                SUM(c.credit) as total_credits
            FROM scores s
            JOIN courses c ON s.course_id = c.course_id
            JOIN grade_levels gl ON s.score >= gl.min_score AND s.score <= gl.max_score
            WHERE s.student_id = ?
        '''
        
        params = [student_id]
        
        if academic_year:
            query += ' AND s.academic_year = ?'
            params.append(academic_year)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result
    
    def verify_user(self, username, password):
        """验证用户登录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        hashed_password = self.hash_password(password)
        
        cursor.execute('''
            SELECT user_id, username FROM users 
            WHERE username = ? AND password = ?
        ''', (username, hashed_password))
        
        result = cursor.fetchone()
        conn.close()
        return result
    
    # ==================== 学生信息管理方法 ====================
    
    def create_student(self, user_id, student_number, name, gender=None, 
                      birthday=None, major=None, grade=None, class_name=None, address=None, photo_url=None):
        """创建学生信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO students 
                (user_id, student_number, name, gender, birthday, major, grade, class_name, address, photo_url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, student_number, name, gender, birthday, major, grade, class_name, address, photo_url))
            conn.commit()
            student_id = cursor.lastrowid
            conn.close()
            return student_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_student(self, student_id=None, student_number=None, user_id=None):
        """获取学生信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if student_id:
            cursor.execute('SELECT * FROM students WHERE student_id = ?', (student_id,))
        elif student_number:
            cursor.execute('SELECT * FROM students WHERE student_number = ?', (student_number,))
        elif user_id:
            cursor.execute('SELECT * FROM students WHERE user_id = ?', (user_id,))
        else:
            conn.close()
            return None
            
        result = cursor.fetchone()
        conn.close()
        return result
    
    def update_student(self, student_id, **kwargs):
        """更新学生信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'student_number': 'student_number',
            'name': 'name',
            'gender': 'gender',
            'birthday': 'birthday',
            'major': 'major',
            'grade': 'grade',
            'class_name': 'class_name',
            'address': 'address',
            'photo_url': 'photo_url'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE students SET {', '.join(updates)} WHERE student_id = ?"
            params.append(student_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_student(self, student_id):
        """删除学生信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM students WHERE student_id = ?', (student_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def get_all_students(self):
        """获取所有学生信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, u.username 
            FROM students s 
            LEFT JOIN users u ON s.user_id = u.user_id 
            ORDER BY s.create_time DESC
        ''')
        results = cursor.fetchall()
        conn.close()
        return results
    
    # ==================== 课程管理方法 ====================
    
    def create_course(self, course_code, course_name, credit=1, course_type='必修', description=None, 
                     teacher=None, classroom=None, schedule=None):
        """创建课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO courses (course_code, course_name, credit, course_type, description, teacher, classroom, schedule)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (course_code, course_name, credit, course_type, description, teacher, classroom, schedule))
            conn.commit()
            course_id = cursor.lastrowid
            conn.close()
            return course_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_course(self, course_id=None, course_code=None):
        """获取课程信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if course_id:
            cursor.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        elif course_code:
            cursor.execute('SELECT * FROM courses WHERE course_code = ?', (course_code,))
        else:
            conn.close()
            return None
            
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_all_courses(self):
        """获取所有课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM courses ORDER BY course_code')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_course_details(self, course_id):
        """获取课程详细信息，包括学生成绩"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取课程基本信息
        cursor.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        course = cursor.fetchone()
        
        if not course:
            conn.close()
            return None
            
        # 获取该课程的学生成绩
        cursor.execute('''
            SELECT s.student_id, s.student_number, s.name, s.class_name, s.gender, s.address,
                   sc.score, sc.semester, sc.academic_year, sc.exam_type, sc.remarks, sc.create_time
            FROM students s
            LEFT JOIN scores sc ON s.student_id = sc.student_id AND sc.course_id = ?
            WHERE sc.score_id IS NOT NULL
            ORDER BY s.student_number
        ''', (course_id,))
        students_with_scores = cursor.fetchall()
        
        conn.close()
        
        return {
            'course_info': course,
            'students': students_with_scores
        }
    
    def get_course_statistics(self, course_id):
        """获取课程统计信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取成绩统计
        cursor.execute('''
            SELECT 
                COUNT(*) as total_students,
                AVG(sc.score) as avg_score,
                MAX(sc.score) as max_score,
                MIN(sc.score) as min_score
            FROM scores sc
            WHERE sc.course_id = ?
        ''', (course_id,))
        basic_stats = cursor.fetchone()
        
        # 获取等级分布
        cursor.execute('''
            SELECT 
                CASE 
                    WHEN sc.score >= 90 THEN '优秀(90-100)'
                    WHEN sc.score >= 80 THEN '良好(80-89)'
                    WHEN sc.score >= 70 THEN '中等(70-79)'
                    WHEN sc.score >= 60 THEN '及格(60-69)'
                    ELSE '不及格(<60)'
                END as grade_level,
                COUNT(*) as count
            FROM scores sc
            WHERE sc.course_id = ?
            GROUP BY grade_level
            ORDER BY MIN(sc.score) DESC
        ''', (course_id,))
        grade_distribution = cursor.fetchall()
        
        conn.close()
        
        return {
            'basic_stats': basic_stats,
            'grade_distribution': grade_distribution
        }
    
    def update_course(self, course_id, **kwargs):
        """更新课程信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'course_code': 'course_code',
            'course_name': 'course_name',
            'credit': 'credit',
            'course_type': 'course_type',
            'description': 'description'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE courses SET {', '.join(updates)} WHERE course_id = ?"
            params.append(course_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_course(self, course_id):
        """删除课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 先删除相关成绩
        cursor.execute('DELETE FROM scores WHERE course_id = ?', (course_id,))
        cursor.execute('DELETE FROM courses WHERE course_id = ?', (course_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    # ==================== 成绩管理方法 ====================
    
    def create_score(self, student_id, course_id, score, semester, academic_year, 
                    exam_type='期末考试', remarks=None):
        """创建成绩记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO scores (student_id, course_id, score, semester, academic_year, exam_type, remarks)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (student_id, course_id, score, semester, academic_year, exam_type, remarks))
            conn.commit()
            score_id = cursor.lastrowid
            conn.close()
            return score_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_score(self, score_id=None, student_id=None, course_id=None):
        """获取成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if score_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.score_id = ?
            ''', (score_id,))
        elif student_id and course_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.student_id = ? AND s.course_id = ?
            ''', (student_id, course_id))
        elif student_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.student_id = ?
                ORDER BY s.academic_year DESC, s.semester DESC
            ''', (student_id,))
        elif course_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.course_id = ?
                ORDER BY s.score DESC
            ''', (course_id,))
        else:
            conn.close()
            return None
            
        if score_id:
            result = cursor.fetchone()
        else:
            result = cursor.fetchall()
            
        conn.close()
        return result
    
    def get_all_scores(self):
        """获取所有成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, st.name as student_name, st.student_number, 
                   c.course_code, c.course_name, c.credit
            FROM scores s
            JOIN students st ON s.student_id = st.student_id
            JOIN courses c ON s.course_id = c.course_id
            ORDER BY s.create_time DESC
        ''')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def update_score(self, score_id, **kwargs):
        """更新成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'score': 'score',
            'semester': 'semester',
            'academic_year': 'academic_year',
            'exam_type': 'exam_type',
            'remarks': 'remarks'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE scores SET {', '.join(updates)} WHERE score_id = ?"
            params.append(score_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_score(self, score_id):
        """删除成绩"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM scores WHERE score_id = ?', (score_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def search_scores(self, **criteria):
        """搜索成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        conditions = []
        params = []
        
        if criteria.get('student_name'):
            conditions.append('st.name LIKE ?')
            params.append(f"%{criteria['student_name']}%")
        
        if criteria.get('student_number'):
            conditions.append('st.student_number LIKE ?')
            params.append(f"%{criteria['student_number']}%")
        
        if criteria.get('course_name'):
            conditions.append('c.course_name LIKE ?')
            params.append(f"%{criteria['course_name']}%")
        
        if criteria.get('course_code'):
            conditions.append('c.course_code LIKE ?')
            params.append(f"%{criteria['course_code']}%")
        
        if criteria.get('academic_year'):
            conditions.append('s.academic_year = ?')
            params.append(criteria['academic_year'])
        
        if criteria.get('semester'):
            conditions.append('s.semester = ?')
            params.append(criteria['semester'])
        
        if criteria.get('min_score') is not None:
            conditions.append('s.score >= ?')
            params.append(criteria['min_score'])
        
        if criteria.get('max_score') is not None:
            conditions.append('s.score <= ?')
            params.append(criteria['max_score'])
        
        query = '''
            SELECT s.*, st.name as student_name, st.student_number, 
                   c.course_code, c.course_name, c.credit
            FROM scores s
            JOIN students st ON s.student_id = st.student_id
            JOIN courses c ON s.course_id = c.course_id
        '''
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        query += ' ORDER BY s.create_time DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    # ==================== 成绩统计分析方法 ====================
    
    def get_score_statistics(self, course_id=None, academic_year=None, semester=None):
        """获取成绩统计信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                COUNT(*) as total_count,
                AVG(s.score) as avg_score,
                MAX(s.score) as max_score,
                MIN(s.score) as min_score,
                COUNT(CASE WHEN s.score >= 90 THEN 1 END) as excellent_count,
                COUNT(CASE WHEN s.score >= 80 AND s.score < 90 THEN 1 END) as good_count,
                COUNT(CASE WHEN s.score >= 70 AND s.score < 80 THEN 1 END) as medium_count,
                COUNT(CASE WHEN s.score >= 60 AND s.score < 70 THEN 1 END) as pass_count,
                COUNT(CASE WHEN s.score < 60 THEN 1 END) as fail_count
            FROM scores s
            JOIN courses c ON s.course_id = c.course_id
        '''
        
        params = []
        conditions = []
        
        if course_id:
            conditions.append('s.course_id = ?')
            params.append(course_id)
        
        if academic_year:
            conditions.append('s.academic_year = ?')
            params.append(academic_year)
        
        if semester:
            conditions.append('s.semester = ?')
            params.append(semester)
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_grade_distribution(self, course_id=None, academic_year=None, semester=None):
        """获取成绩等级分布"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                gl.level_name,
                gl.min_score,
                gl.max_score,
                COUNT(s.score_id) as count
            FROM grade_levels gl
            LEFT JOIN scores s ON s.score >= gl.min_score AND s.score <= gl.max_score
        '''
        
        params = []
        conditions = []
        
        if course_id:
            conditions.append('s.course_id = ?')
            params.append(course_id)
        
        if academic_year:
            conditions.append('s.academic_year = ?')
            params.append(academic_year)
        
        if semester:
            conditions.append('s.semester = ?')
            params.append(semester)
        
        if conditions:
            query += ' JOIN courses c ON s.course_id = c.course_id WHERE ' + ' AND '.join(conditions)
        
        query += ' GROUP BY gl.level_name, gl.min_score, gl.max_score ORDER BY gl.min_score DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_student_gpa(self, student_id, academic_year=None):
        """计算学生GPA"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                AVG(gl.gpa) as gpa,
                SUM(c.credit * gl.gpa) / SUM(c.credit) as weighted_gpa,
                SUM(c.credit) as total_credits
            FROM scores s
            JOIN courses c ON s.course_id = c.course_id
            JOIN grade_levels gl ON s.score >= gl.min_score AND s.score <= gl.max_score
            WHERE s.student_id = ?
        '''
        
        params = [student_id]
        
        if academic_year:
            query += ' AND s.academic_year = ?'
            params.append(academic_year)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result
    
    def search_students(self, keyword):
        """搜索学生信息（关键字搜索）"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, u.username 
            FROM students s 
            LEFT JOIN users u ON s.user_id = u.user_id 
            WHERE s.name LIKE ? OR s.student_number LIKE ? OR s.major LIKE ?
            ORDER BY s.create_time DESC
        ''', (f'%{keyword}%', f'%{keyword}%', f'%{keyword}%'))
        results = cursor.fetchall()
        conn.close()
        return results
    
    # ==================== 课程管理方法 ====================
    
    def create_course(self, course_code, course_name, credit=1, course_type='必修', description=None, 
                     teacher=None, classroom=None, schedule=None):
        """创建课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO courses (course_code, course_name, credit, course_type, description, teacher, classroom, schedule)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (course_code, course_name, credit, course_type, description, teacher, classroom, schedule))
            conn.commit()
            course_id = cursor.lastrowid
            conn.close()
            return course_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_course(self, course_id=None, course_code=None):
        """获取课程信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if course_id:
            cursor.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        elif course_code:
            cursor.execute('SELECT * FROM courses WHERE course_code = ?', (course_code,))
        else:
            conn.close()
            return None
            
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_all_courses(self):
        """获取所有课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM courses ORDER BY course_code')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_course_details(self, course_id):
        """获取课程详细信息，包括学生成绩"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取课程基本信息
        cursor.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        course = cursor.fetchone()
        
        if not course:
            conn.close()
            return None
            
        # 获取该课程的学生成绩
        cursor.execute('''
            SELECT s.student_id, s.student_number, s.name, s.class_name, s.gender, s.address,
                   sc.score, sc.semester, sc.academic_year, sc.exam_type, sc.remarks, sc.create_time
            FROM students s
            LEFT JOIN scores sc ON s.student_id = sc.student_id AND sc.course_id = ?
            WHERE sc.score_id IS NOT NULL
            ORDER BY s.student_number
        ''', (course_id,))
        students_with_scores = cursor.fetchall()
        
        conn.close()
        
        return {
            'course_info': course,
            'students': students_with_scores
        }
    
    def get_course_statistics(self, course_id):
        """获取课程统计信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取成绩统计
        cursor.execute('''
            SELECT 
                COUNT(*) as total_students,
                AVG(sc.score) as avg_score,
                MAX(sc.score) as max_score,
                MIN(sc.score) as min_score
            FROM scores sc
            WHERE sc.course_id = ?
        ''', (course_id,))
        basic_stats = cursor.fetchone()
        
        # 获取等级分布
        cursor.execute('''
            SELECT 
                CASE 
                    WHEN sc.score >= 90 THEN '优秀(90-100)'
                    WHEN sc.score >= 80 THEN '良好(80-89)'
                    WHEN sc.score >= 70 THEN '中等(70-79)'
                    WHEN sc.score >= 60 THEN '及格(60-69)'
                    ELSE '不及格(<60)'
                END as grade_level,
                COUNT(*) as count
            FROM scores sc
            WHERE sc.course_id = ?
            GROUP BY grade_level
            ORDER BY MIN(sc.score) DESC
        ''', (course_id,))
        grade_distribution = cursor.fetchall()
        
        conn.close()
        
        return {
            'basic_stats': basic_stats,
            'grade_distribution': grade_distribution
        }
    
    def update_course(self, course_id, **kwargs):
        """更新课程信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'course_code': 'course_code',
            'course_name': 'course_name',
            'credit': 'credit',
            'course_type': 'course_type',
            'description': 'description'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE courses SET {', '.join(updates)} WHERE course_id = ?"
            params.append(course_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_course(self, course_id):
        """删除课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 先删除相关成绩
        cursor.execute('DELETE FROM scores WHERE course_id = ?', (course_id,))
        cursor.execute('DELETE FROM courses WHERE course_id = ?', (course_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    # ==================== 成绩管理方法 ====================
    
    def create_score(self, student_id, course_id, score, semester, academic_year, 
                    exam_type='期末考试', remarks=None):
        """创建成绩记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO scores (student_id, course_id, score, semester, academic_year, exam_type, remarks)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (student_id, course_id, score, semester, academic_year, exam_type, remarks))
            conn.commit()
            score_id = cursor.lastrowid
            conn.close()
            return score_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_score(self, score_id=None, student_id=None, course_id=None):
        """获取成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if score_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.score_id = ?
            ''', (score_id,))
        elif student_id and course_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.student_id = ? AND s.course_id = ?
            ''', (student_id, course_id))
        elif student_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.student_id = ?
                ORDER BY s.academic_year DESC, s.semester DESC
            ''', (student_id,))
        elif course_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.course_id = ?
                ORDER BY s.score DESC
            ''', (course_id,))
        else:
            conn.close()
            return None
            
        if score_id:
            result = cursor.fetchone()
        else:
            result = cursor.fetchall()
            
        conn.close()
        return result
    
    def get_all_scores(self):
        """获取所有成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, st.name as student_name, st.student_number, 
                   c.course_code, c.course_name, c.credit
            FROM scores s
            JOIN students st ON s.student_id = st.student_id
            JOIN courses c ON s.course_id = c.course_id
            ORDER BY s.create_time DESC
        ''')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def update_score(self, score_id, **kwargs):
        """更新成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'score': 'score',
            'semester': 'semester',
            'academic_year': 'academic_year',
            'exam_type': 'exam_type',
            'remarks': 'remarks'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE scores SET {', '.join(updates)} WHERE score_id = ?"
            params.append(score_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_score(self, score_id):
        """删除成绩"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM scores WHERE score_id = ?', (score_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def search_scores(self, **criteria):
        """搜索成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        conditions = []
        params = []
        
        if criteria.get('student_name'):
            conditions.append('st.name LIKE ?')
            params.append(f"%{criteria['student_name']}%")
        
        if criteria.get('student_number'):
            conditions.append('st.student_number LIKE ?')
            params.append(f"%{criteria['student_number']}%")
        
        if criteria.get('course_name'):
            conditions.append('c.course_name LIKE ?')
            params.append(f"%{criteria['course_name']}%")
        
        if criteria.get('course_code'):
            conditions.append('c.course_code LIKE ?')
            params.append(f"%{criteria['course_code']}%")
        
        if criteria.get('academic_year'):
            conditions.append('s.academic_year = ?')
            params.append(criteria['academic_year'])
        
        if criteria.get('semester'):
            conditions.append('s.semester = ?')
            params.append(criteria['semester'])
        
        if criteria.get('min_score') is not None:
            conditions.append('s.score >= ?')
            params.append(criteria['min_score'])
        
        if criteria.get('max_score') is not None:
            conditions.append('s.score <= ?')
            params.append(criteria['max_score'])
        
        query = '''
            SELECT s.*, st.name as student_name, st.student_number, 
                   c.course_code, c.course_name, c.credit
            FROM scores s
            JOIN students st ON s.student_id = st.student_id
            JOIN courses c ON s.course_id = c.course_id
        '''
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        query += ' ORDER BY s.create_time DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    # ==================== 成绩统计分析方法 ====================
    
    def get_score_statistics(self, course_id=None, academic_year=None, semester=None):
        """获取成绩统计信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                COUNT(*) as total_count,
                AVG(s.score) as avg_score,
                MAX(s.score) as max_score,
                MIN(s.score) as min_score,
                COUNT(CASE WHEN s.score >= 90 THEN 1 END) as excellent_count,
                COUNT(CASE WHEN s.score >= 80 AND s.score < 90 THEN 1 END) as good_count,
                COUNT(CASE WHEN s.score >= 70 AND s.score < 80 THEN 1 END) as medium_count,
                COUNT(CASE WHEN s.score >= 60 AND s.score < 70 THEN 1 END) as pass_count,
                COUNT(CASE WHEN s.score < 60 THEN 1 END) as fail_count
            FROM scores s
            JOIN courses c ON s.course_id = c.course_id
        '''
        
        params = []
        conditions = []
        
        if course_id:
            conditions.append('s.course_id = ?')
            params.append(course_id)
        
        if academic_year:
            conditions.append('s.academic_year = ?')
            params.append(academic_year)
        
        if semester:
            conditions.append('s.semester = ?')
            params.append(semester)
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_grade_distribution(self, course_id=None, academic_year=None, semester=None):
        """获取成绩等级分布"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                gl.level_name,
                gl.min_score,
                gl.max_score,
                COUNT(s.score_id) as count
            FROM grade_levels gl
            LEFT JOIN scores s ON s.score >= gl.min_score AND s.score <= gl.max_score
        '''
        
        params = []
        conditions = []
        
        if course_id:
            conditions.append('s.course_id = ?')
            params.append(course_id)
        
        if academic_year:
            conditions.append('s.academic_year = ?')
            params.append(academic_year)
        
        if semester:
            conditions.append('s.semester = ?')
            params.append(semester)
        
        if conditions:
            query += ' JOIN courses c ON s.course_id = c.course_id WHERE ' + ' AND '.join(conditions)
        
        query += ' GROUP BY gl.level_name, gl.min_score, gl.max_score ORDER BY gl.min_score DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_student_gpa(self, student_id, academic_year=None):
        """计算学生GPA"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                AVG(gl.gpa) as gpa,
                SUM(c.credit * gl.gpa) / SUM(c.credit) as weighted_gpa,
                SUM(c.credit) as total_credits
            FROM scores s
            JOIN courses c ON s.course_id = c.course_id
            JOIN grade_levels gl ON s.score >= gl.min_score AND s.score <= gl.max_score
            WHERE s.student_id = ?
        '''
        
        params = [student_id]
        
        if academic_year:
            query += ' AND s.academic_year = ?'
            params.append(academic_year)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result
    
    def search_students_advanced(self, name=None, student_number=None, gender=None, 
                                 major=None, grade=None, class_name=None):
        """高级多条件搜索学生信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 构建查询条件
        conditions = []
        params = []
        
        if name:
            conditions.append('s.name LIKE ?')
            params.append(f'%{name}%')
        
        if student_number:
            conditions.append('s.student_number LIKE ?')
            params.append(f'%{student_number}%')
        
        if gender:
            conditions.append('s.gender = ?')
            params.append(gender)
        
        if major:
            conditions.append('s.major LIKE ?')
            params.append(f'%{major}%')
        
        if grade:
            conditions.append('s.grade LIKE ?')
            params.append(f'%{grade}%')
        
        if class_name:
            conditions.append('s.class_name LIKE ?')
            params.append(f'%{class_name}%')
        
        # 构建完整查询语句
        query = '''
            SELECT s.*, u.username 
            FROM students s 
            LEFT JOIN users u ON s.user_id = u.user_id 
        '''
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        query += ' ORDER BY s.create_time DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    # ==================== 课程管理方法 ====================
    
    def create_course(self, course_code, course_name, credit=1, course_type='必修', description=None, 
                     teacher=None, classroom=None, schedule=None):
        """创建课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO courses (course_code, course_name, credit, course_type, description, teacher, classroom, schedule)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (course_code, course_name, credit, course_type, description, teacher, classroom, schedule))
            conn.commit()
            course_id = cursor.lastrowid
            conn.close()
            return course_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_course(self, course_id=None, course_code=None):
        """获取课程信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if course_id:
            cursor.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        elif course_code:
            cursor.execute('SELECT * FROM courses WHERE course_code = ?', (course_code,))
        else:
            conn.close()
            return None
            
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_all_courses(self):
        """获取所有课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM courses ORDER BY course_code')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_course_details(self, course_id):
        """获取课程详细信息，包括学生成绩"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取课程基本信息
        cursor.execute('SELECT * FROM courses WHERE course_id = ?', (course_id,))
        course = cursor.fetchone()
        
        if not course:
            conn.close()
            return None
            
        # 获取该课程的学生成绩
        cursor.execute('''
            SELECT s.student_id, s.student_number, s.name, s.class_name, s.gender, s.address,
                   sc.score, sc.semester, sc.academic_year, sc.exam_type, sc.remarks, sc.create_time
            FROM students s
            LEFT JOIN scores sc ON s.student_id = sc.student_id AND sc.course_id = ?
            WHERE sc.score_id IS NOT NULL
            ORDER BY s.student_number
        ''', (course_id,))
        students_with_scores = cursor.fetchall()
        
        conn.close()
        
        return {
            'course_info': course,
            'students': students_with_scores
        }
    
    def get_course_statistics(self, course_id):
        """获取课程统计信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 获取成绩统计
        cursor.execute('''
            SELECT 
                COUNT(*) as total_students,
                AVG(sc.score) as avg_score,
                MAX(sc.score) as max_score,
                MIN(sc.score) as min_score
            FROM scores sc
            WHERE sc.course_id = ?
        ''', (course_id,))
        basic_stats = cursor.fetchone()
        
        # 获取等级分布
        cursor.execute('''
            SELECT 
                CASE 
                    WHEN sc.score >= 90 THEN '优秀(90-100)'
                    WHEN sc.score >= 80 THEN '良好(80-89)'
                    WHEN sc.score >= 70 THEN '中等(70-79)'
                    WHEN sc.score >= 60 THEN '及格(60-69)'
                    ELSE '不及格(<60)'
                END as grade_level,
                COUNT(*) as count
            FROM scores sc
            WHERE sc.course_id = ?
            GROUP BY grade_level
            ORDER BY MIN(sc.score) DESC
        ''', (course_id,))
        grade_distribution = cursor.fetchall()
        
        conn.close()
        
        return {
            'basic_stats': basic_stats,
            'grade_distribution': grade_distribution
        }
    
    def update_course(self, course_id, **kwargs):
        """更新课程信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'course_code': 'course_code',
            'course_name': 'course_name',
            'credit': 'credit',
            'course_type': 'course_type',
            'description': 'description'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE courses SET {', '.join(updates)} WHERE course_id = ?"
            params.append(course_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_course(self, course_id):
        """删除课程"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # 先删除相关成绩
        cursor.execute('DELETE FROM scores WHERE course_id = ?', (course_id,))
        cursor.execute('DELETE FROM courses WHERE course_id = ?', (course_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    # ==================== 成绩管理方法 ====================
    
    def create_score(self, student_id, course_id, score, semester, academic_year, 
                    exam_type='期末考试', remarks=None):
        """创建成绩记录"""
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO scores (student_id, course_id, score, semester, academic_year, exam_type, remarks)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (student_id, course_id, score, semester, academic_year, exam_type, remarks))
            conn.commit()
            score_id = cursor.lastrowid
            conn.close()
            return score_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_score(self, score_id=None, student_id=None, course_id=None):
        """获取成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if score_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.score_id = ?
            ''', (score_id,))
        elif student_id and course_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.student_id = ? AND s.course_id = ?
            ''', (student_id, course_id))
        elif student_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.student_id = ?
                ORDER BY s.academic_year DESC, s.semester DESC
            ''', (student_id,))
        elif course_id:
            cursor.execute('''
                SELECT s.*, st.name as student_name, st.student_number, 
                       c.course_code, c.course_name, c.credit
                FROM scores s
                JOIN students st ON s.student_id = st.student_id
                JOIN courses c ON s.course_id = c.course_id
                WHERE s.course_id = ?
                ORDER BY s.score DESC
            ''', (course_id,))
        else:
            conn.close()
            return None
            
        if score_id:
            result = cursor.fetchone()
        else:
            result = cursor.fetchall()
            
        conn.close()
        return result
    
    def get_all_scores(self):
        """获取所有成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, st.name as student_name, st.student_number, 
                   c.course_code, c.course_name, c.credit
            FROM scores s
            JOIN students st ON s.student_id = st.student_id
            JOIN courses c ON s.course_id = c.course_id
            ORDER BY s.create_time DESC
        ''')
        results = cursor.fetchall()
        conn.close()
        return results
    
    def update_score(self, score_id, **kwargs):
        """更新成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        updates = []
        params = []
        
        field_mapping = {
            'score': 'score',
            'semester': 'semester',
            'academic_year': 'academic_year',
            'exam_type': 'exam_type',
            'remarks': 'remarks'
        }
        
        for key, value in kwargs.items():
            if key in field_mapping and value is not None:
                updates.append(f'{field_mapping[key]} = ?')
                params.append(value)
        
        if updates:
            updates.append('update_time = CURRENT_TIMESTAMP')
            query = f"UPDATE scores SET {', '.join(updates)} WHERE score_id = ?"
            params.append(score_id)
            
            cursor.execute(query, params)
            conn.commit()
            success = cursor.rowcount > 0
        else:
            success = False
            
        conn.close()
        return success
    
    def delete_score(self, score_id):
        """删除成绩"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM scores WHERE score_id = ?', (score_id,))
        
        conn.commit()
        success = cursor.rowcount > 0
        conn.close()
        return success
    
    def search_scores(self, **criteria):
        """搜索成绩信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        conditions = []
        params = []
        
        if criteria.get('student_name'):
            conditions.append('st.name LIKE ?')
            params.append(f"%{criteria['student_name']}%")
        
        if criteria.get('student_number'):
            conditions.append('st.student_number LIKE ?')
            params.append(f"%{criteria['student_number']}%")
        
        if criteria.get('course_name'):
            conditions.append('c.course_name LIKE ?')
            params.append(f"%{criteria['course_name']}%")
        
        if criteria.get('course_code'):
            conditions.append('c.course_code LIKE ?')
            params.append(f"%{criteria['course_code']}%")
        
        if criteria.get('academic_year'):
            conditions.append('s.academic_year = ?')
            params.append(criteria['academic_year'])
        
        if criteria.get('semester'):
            conditions.append('s.semester = ?')
            params.append(criteria['semester'])
        
        if criteria.get('min_score') is not None:
            conditions.append('s.score >= ?')
            params.append(criteria['min_score'])
        
        if criteria.get('max_score') is not None:
            conditions.append('s.score <= ?')
            params.append(criteria['max_score'])
        
        query = '''
            SELECT s.*, st.name as student_name, st.student_number, 
                   c.course_code, c.course_name, c.credit
            FROM scores s
            JOIN students st ON s.student_id = st.student_id
            JOIN courses c ON s.course_id = c.course_id
        '''
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        query += ' ORDER BY s.create_time DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    # ==================== 成绩统计分析方法 ====================
    
    def get_score_statistics(self, course_id=None, academic_year=None, semester=None):
        """获取成绩统计信息"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                COUNT(*) as total_count,
                AVG(s.score) as avg_score,
                MAX(s.score) as max_score,
                MIN(s.score) as min_score,
                COUNT(CASE WHEN s.score >= 90 THEN 1 END) as excellent_count,
                COUNT(CASE WHEN s.score >= 80 AND s.score < 90 THEN 1 END) as good_count,
                COUNT(CASE WHEN s.score >= 70 AND s.score < 80 THEN 1 END) as medium_count,
                COUNT(CASE WHEN s.score >= 60 AND s.score < 70 THEN 1 END) as pass_count,
                COUNT(CASE WHEN s.score < 60 THEN 1 END) as fail_count
            FROM scores s
            JOIN courses c ON s.course_id = c.course_id
        '''
        
        params = []
        conditions = []
        
        if course_id:
            conditions.append('s.course_id = ?')
            params.append(course_id)
        
        if academic_year:
            conditions.append('s.academic_year = ?')
            params.append(academic_year)
        
        if semester:
            conditions.append('s.semester = ?')
            params.append(semester)
        
        if conditions:
            query += ' WHERE ' + ' AND '.join(conditions)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result
    
    def get_grade_distribution(self, course_id=None, academic_year=None, semester=None):
        """获取成绩等级分布"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                gl.level_name,
                gl.min_score,
                gl.max_score,
                COUNT(s.score_id) as count
            FROM grade_levels gl
            LEFT JOIN scores s ON s.score >= gl.min_score AND s.score <= gl.max_score
        '''
        
        params = []
        conditions = []
        
        if course_id:
            conditions.append('s.course_id = ?')
            params.append(course_id)
        
        if academic_year:
            conditions.append('s.academic_year = ?')
            params.append(academic_year)
        
        if semester:
            conditions.append('s.semester = ?')
            params.append(semester)
        
        if conditions:
            query += ' JOIN courses c ON s.course_id = c.course_id WHERE ' + ' AND '.join(conditions)
        
        query += ' GROUP BY gl.level_name, gl.min_score, gl.max_score ORDER BY gl.min_score DESC'
        
        cursor.execute(query, params)
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_student_gpa(self, student_id, academic_year=None):
        """计算学生GPA"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                AVG(gl.gpa) as gpa,
                SUM(c.credit * gl.gpa) / SUM(c.credit) as weighted_gpa,
                SUM(c.credit) as total_credits
            FROM scores s
            JOIN courses c ON s.course_id = c.course_id
            JOIN grade_levels gl ON s.score >= gl.min_score AND s.score <= gl.max_score
            WHERE s.student_id = ?
        '''
        
        params = [student_id]
        
        if academic_year:
            query += ' AND s.academic_year = ?'
            params.append(academic_year)
        
        cursor.execute(query, params)
        result = cursor.fetchone()
        conn.close()
        return result