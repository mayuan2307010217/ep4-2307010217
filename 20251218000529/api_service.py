"""
实验二：WEB服务应用
学生信息管理系统 - RESTful API服务

功能分析：
1. 用户管理服务
   - POST /api/users - 创建用户
   - GET /api/users - 获取所有用户
   - GET /api/users/{id} - 获取指定用户
   - PUT /api/users/{id} - 更新用户信息
   - DELETE /api/users/{id} - 删除用户
   - POST /api/users/login - 用户登录认证

2. 学生信息管理服务
   - POST /api/students - 创建学生信息
   - GET /api/students - 获取所有学生信息
   - GET /api/students/{id} - 获取指定学生信息
   - PUT /api/students/{id} - 更新学生信息
   - DELETE /api/students/{id} - 删除学生信息
   - GET /api/students/search - 多条件查询学生信息

3. 统计服务
   - GET /api/stats - 获取系统统计数据
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from database import DatabaseManager
import functools
import datetime

app = Flask(__name__)
app.secret_key = 'web-service-secret-key'

# 启用CORS支持，允许跨域访问
CORS(app, origins=['*'], methods=['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'], allow_headers=['Content-Type', 'Authorization'])

# 初始化数据库管理器
db = DatabaseManager()

def validate_user_session():
    """验证用户会话"""
    # 在实际应用中，这里应该验证JWT token或session
    # 为简化，这里暂时返回True
    return True

def handle_api_error(func):
    """API错误处理装饰器"""
    @functools.wraps(func)
    def decorated_function(*args, **kwargs):
        try:
            if not validate_user_session():
                return jsonify({'error': '未授权访问'}), 401
            
            result = func(*args, **kwargs)
            return result
        except Exception as e:
            return jsonify({'error': f'服务器内部错误: {str(e)}'}), 500
    return decorated_function

def success_response(data=None, message="操作成功"):
    """标准成功响应"""
    response = {
        'status': 'success',
        'message': message,
        'timestamp': datetime.datetime.now().isoformat()
    }
    if data is not None:
        response['data'] = data
    return jsonify(response)

def error_response(message, code=400):
    """标准错误响应"""
    return jsonify({
        'status': 'error',
        'message': message,
        'timestamp': datetime.datetime.now().isoformat()
    }), code

# ==================== 用户管理API服务 ====================

@app.route('/api/users', methods=['POST'])
@handle_api_error
def create_user_service():
    """创建用户服务"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return error_response('用户名和密码不能为空')
    
    user_id = db.create_user(
        data['username'],
        data['password'],
        data.get('email'),
        data.get('phone')
    )
    
    if user_id:
        return success_response({'user_id': user_id}, '用户创建成功')
    else:
        return error_response('用户名已存在')

@app.route('/api/users', methods=['GET'])
@handle_api_error
def get_users_service():
    """获取所有用户服务"""
    users = db.get_all_users()
    user_list = []
    
    for user in users:
        user_list.append({
            'user_id': user[0],
            'username': user[1],
            'email': user[3],
            'phone': user[4],
            'create_time': user[5],
            'update_time': user[6]
        })
    
    return success_response(user_list, '获取用户列表成功')

@app.route('/api/users/<int:user_id>', methods=['GET'])
@handle_api_error
def get_user_service(user_id):
    """获取指定用户服务"""
    user = db.get_user(user_id=user_id)
    
    if user:
        user_data = {
            'user_id': user[0],
            'username': user[1],
            'email': user[3],
            'phone': user[4],
            'create_time': user[5],
            'update_time': user[6]
        }
        return success_response(user_data, '获取用户信息成功')
    else:
        return error_response('用户不存在', 404)

@app.route('/api/users/<int:user_id>', methods=['PUT'])
@handle_api_error
def update_user_service(user_id):
    """更新用户服务"""
    data = request.get_json()
    
    if not data:
        return error_response('请提供更新数据')
    
    success = db.update_user(
        user_id,
        data.get('username'),
        data.get('email'),
        data.get('phone')
    )
    
    if success:
        return success_response(None, '用户信息更新成功')
    else:
        return error_response('更新失败')

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@handle_api_error
def delete_user_service(user_id):
    """删除用户服务"""
    success = db.delete_user(user_id)
    
    if success:
        return success_response(None, '用户删除成功')
    else:
        return error_response('删除失败', 404)

@app.route('/api/users/login', methods=['POST'])
@handle_api_error
def login_service():
    """用户登录服务"""
    data = request.get_json()
    
    if not data or not data.get('username') or not data.get('password'):
        return error_response('用户名和密码不能为空')
    
    result = db.verify_user(data['username'], data['password'])
    
    if result:
        return success_response({
            'user_id': result[0],
            'username': result[1]
        }, '登录成功')
    else:
        return error_response('用户名或密码错误', 401)

# ==================== 学生信息管理API服务 ====================

@app.route('/api/students', methods=['POST'])
@handle_api_error
def create_student_service():
    """创建学生信息服务"""
    data = request.get_json()
    
    required_fields = ['user_id', 'student_number', 'name']
    for field in required_fields:
        if not data or not data.get(field):
            return error_response(f'{field} 不能为空')
    
    student_id = db.create_student(
        data['user_id'],
        data['student_number'],
        data['name'],
        data.get('gender'),
        data.get('birthday'),
        data.get('major'),
        data.get('grade'),
        data.get('class_name'),
        data.get('address')
    )
    
    if student_id:
        return success_response({'student_id': student_id}, '学生信息创建成功')
    else:
        return error_response('学号已存在')

@app.route('/api/students', methods=['GET'])
@handle_api_error
def get_students_service():
    """获取所有学生信息服务"""
    students = db.get_all_students()
    student_list = []
    
    for student in students:
        student_list.append({
            'student_id': student[0],
            'user_id': student[1],
            'student_number': student[2],
            'name': student[3],
            'gender': student[4],
            'birthday': student[5],
            'major': student[6],
            'grade': student[7],
            'class_name': student[8],
            'address': student[9],
            'create_time': student[10],
            'username': student[11]
        })
    
    return success_response(student_list, '获取学生列表成功')

@app.route('/api/students/<int:student_id>', methods=['GET'])
@handle_api_error
def get_student_service(student_id):
    """获取指定学生信息服务"""
    student = db.get_student(student_id=student_id)
    
    if student:
        student_data = {
            'student_id': student[0],
            'user_id': student[1],
            'student_number': student[2],
            'name': student[3],
            'gender': student[4],
            'birthday': student[5],
            'major': student[6],
            'grade': student[7],
            'class_name': student[8],
            'address': student[9],
            'create_time': student[10]
        }
        return success_response(student_data, '获取学生信息成功')
    else:
        return error_response('学生不存在', 404)

@app.route('/api/students/<int:student_id>', methods=['PUT'])
@handle_api_error
def update_student_service(student_id):
    """更新学生信息服务"""
    data = request.get_json()
    
    if not data:
        return error_response('请提供更新数据')
    
    success = db.update_student(
        student_id,
        user_id=data.get('user_id'),
        student_number=data.get('student_number'),
        name=data.get('name'),
        gender=data.get('gender'),
        birthday=data.get('birthday'),
        major=data.get('major'),
        grade=data.get('grade'),
        class_name=data.get('class_name'),
        address=data.get('address')
    )
    
    if success:
        return success_response(None, '学生信息更新成功')
    else:
        return error_response('更新失败')

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
@handle_api_error
def delete_student_service(student_id):
    """删除学生信息服务"""
    success = db.delete_student(student_id)
    
    if success:
        return success_response(None, '学生信息删除成功')
    else:
        return error_response('删除失败', 404)

# ==================== 多条件查询服务 ====================

@app.route('/api/students/search', methods=['GET'])
@handle_api_error
def search_students_service():
    """学生信息多条件查询服务"""
    # 获取查询参数
    keyword = request.args.get('keyword', '')
    name = request.args.get('name', '')
    student_number = request.args.get('student_number', '')
    major = request.args.get('major', '')
    grade = request.args.get('grade', '')
    gender = request.args.get('gender', '')
    
    # 如果有关键词，使用关键词搜索
    if keyword:
        students = db.search_students(keyword)
    else:
        # 否则获取所有学生，然后在应用层进行多条件筛选
        all_students = db.get_all_students()
        students = []
        
        for student in all_students:
            match = True
            if name and name not in student[3]:
                match = False
            if student_number and student_number not in student[2]:
                match = False
            if major and major not in (student[6] or ''):
                match = False
            if grade and grade not in (student[7] or ''):
                match = False
            if gender and gender != student[4]:
                match = False
            
            if match:
                students.append(student)
    
    student_list = []
    for student in students:
        student_list.append({
            'student_id': student[0],
            'user_id': student[1],
            'student_number': student[2],
            'name': student[3],
            'gender': student[4],
            'birthday': student[5],
            'major': student[6],
            'grade': student[7],
            'class_name': student[8],
            'address': student[9],
            'create_time': student[10],
            'username': student[11]
        })
    
    return success_response(student_list, f'查询成功，找到 {len(student_list)} 条记录')

# ==================== 统计服务 ====================

@app.route('/api/stats', methods=['GET'])
@handle_api_error
def get_stats_service():
    """获取系统统计信息服务"""
    users = db.get_all_users()
    students = db.get_all_students()
    
    stats = {
        'total_users': len(users),
        'total_students': len(students),
        'system_status': 'running',
        'last_update': datetime.datetime.now().isoformat()
    }
    
    # 按专业统计
    major_stats = {}
    grade_stats = {}
    gender_stats = {}
    
    for student in students:
        # 专业统计
        major = student[6] or '未指定'
        major_stats[major] = major_stats.get(major, 0) + 1
        
        # 年级统计
        grade = student[7] or '未指定'
        grade_stats[grade] = grade_stats.get(grade, 0) + 1
        
        # 性别统计
        gender = student[4] or '未指定'
        gender_stats[gender] = gender_stats.get(gender, 0) + 1
    
    stats['major_distribution'] = major_stats
    stats['grade_distribution'] = grade_stats
    stats['gender_distribution'] = gender_stats
    
    return success_response(stats, '获取统计信息成功')

# ==================== API文档服务 ====================

@app.route('/api/docs', methods=['GET'])
def api_docs_service():
    """API文档服务"""
    docs = {
        'title': '学生信息管理系统 API',
        'version': '1.0.0',
        'description': '基于Flask的RESTful API服务',
        'endpoints': {
            '用户管理': {
                'POST /api/users': '创建用户',
                'GET /api/users': '获取所有用户',
                'GET /api/users/{id}': '获取指定用户',
                'PUT /api/users/{id}': '更新用户信息',
                'DELETE /api/users/{id}': '删除用户',
                'POST /api/users/login': '用户登录认证'
            },
            '学生管理': {
                'POST /api/students': '创建学生信息',
                'GET /api/students': '获取所有学生信息',
                'GET /api/students/{id}': '获取指定学生信息',
                'PUT /api/students/{id}': '更新学生信息',
                'DELETE /api/students/{id}': '删除学生信息',
                'GET /api/students/search': '多条件查询学生信息'
            },
            '统计服务': {
                'GET /api/stats': '获取系统统计信息'
            }
        }
    }
    return jsonify(docs)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5001)