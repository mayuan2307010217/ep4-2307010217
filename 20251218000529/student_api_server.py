from flask import Flask, request, jsonify
from flask_cors import CORS
from database import DatabaseManager
import functools

app = Flask(__name__)
CORS(app)  # 启用跨域支持，方便前端调用

# 初始化数据库管理器
db = DatabaseManager()

def login_required(f):
    """API登录验证装饰器"""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        # 简单的API密钥验证（生产环境应该使用更安全的方式）
        api_key = request.headers.get('X-API-Key')
        if not api_key:
            return jsonify({'status': 'error', 'message': '缺少API密钥'}), 401
        
        # 这里应该验证API密钥的有效性
        # 为了演示，我们接受任何非空的API密钥
        if not api_key.strip():
            return jsonify({'status': 'error', 'message': '无效的API密钥'}), 401
            
        return f(*args, **kwargs)
    return decorated_function

@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查接口"""
    return jsonify({
        'status': 'success',
        'message': '学生信息管理系统API服务正常运行',
        'version': '1.0.0'
    })

# ==================== 学生管理API ====================

@app.route('/api/students', methods=['GET'])
@login_required
def get_students():
    """获取所有学生信息"""
    try:
        students_list = db.get_all_students()
        return jsonify({'status': 'success', 'data': students_list})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/students/search', methods=['GET'])
@login_required
def search_students():
    """学生多条件搜索API"""
    try:
        name = request.args.get('name')
        student_number = request.args.get('student_number')
        gender = request.args.get('gender')
        major = request.args.get('major')
        grade = request.args.get('grade')
        class_name = request.args.get('class_name')
        
        students_list = db.search_students_advanced(
            name=name, student_number=student_number, gender=gender,
            major=major, grade=grade, class_name=class_name
        )
        return jsonify({'status': 'success', 'data': students_list})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/students/<int:student_id>', methods=['GET'])
@login_required
def get_student(student_id):
    """获取单个学生信息"""
    try:
        student = db.get_student(student_id=student_id)
        if student:
            return jsonify({'status': 'success', 'data': student})
        else:
            return jsonify({'status': 'error', 'message': '学生不存在'}), 404
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/students', methods=['POST'])
@login_required
def create_student():
    """创建学生信息"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        required_fields = ['user_id', 'student_number', 'name']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'status': 'error', 'message': f'缺少必填字段: {field}'}), 400
        
        student_id = db.create_student(
            user_id=data.get('user_id'),
            student_number=data.get('student_number'),
            name=data.get('name'),
            gender=data.get('gender'),
            birthday=data.get('birthday'),
            major=data.get('major'),
            grade=data.get('grade'),
            class_name=data.get('class_name'),
            address=data.get('address'),
            photo_url=data.get('photo_url')
        )
        
        if student_id:
            return jsonify({
                'status': 'success', 
                'message': '学生创建成功', 
                'student_id': student_id
            }), 201
        else:
            return jsonify({'status': 'error', 'message': '学号已存在'}), 400
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/students/<int:student_id>', methods=['PUT'])
@login_required
def update_student(student_id):
    """更新学生信息"""
    try:
        data = request.get_json()
        
        success = db.update_student(student_id, **data)
        if success:
            return jsonify({'status': 'success', 'message': '学生信息更新成功'})
        else:
            return jsonify({'status': 'error', 'message': '更新失败，学生可能不存在'}), 404
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
@login_required
def delete_student(student_id):
    """删除学生信息"""
    try:
        success = db.delete_student(student_id)
        if success:
            return jsonify({'status': 'success', 'message': '学生删除成功'})
        else:
            return jsonify({'status': 'error', 'message': '删除失败，学生可能不存在'}), 404
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

# ==================== 用户管理API ====================

@app.route('/api/users', methods=['GET'])
@login_required
def get_users():
    """获取所有用户信息"""
    try:
        users_list = db.get_all_users()
        return jsonify({'status': 'success', 'data': users_list})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['GET'])
@login_required
def get_user(user_id):
    """获取单个用户信息"""
    try:
        user = db.get_user(user_id=user_id)
        if user:
            return jsonify({'status': 'success', 'data': user})
        else:
            return jsonify({'status': 'error', 'message': '用户不存在'}), 404
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/users', methods=['POST'])
@login_required
def create_user():
    """创建用户"""
    try:
        data = request.get_json()
        
        # 验证必填字段
        if not data.get('username') or not data.get('password'):
            return jsonify({'status': 'error', 'message': '用户名和密码不能为空'}), 400
        
        user_id = db.create_user(
            username=data.get('username'),
            password=data.get('password'),
            email=data.get('email'),
            phone=data.get('phone')
        )
        
        if user_id:
            return jsonify({
                'status': 'success', 
                'message': '用户创建成功', 
                'user_id': user_id
            }), 201
        else:
            return jsonify({'status': 'error', 'message': '用户名已存在'}), 400
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['PUT'])
@login_required
def update_user(user_id):
    """更新用户信息"""
    try:
        data = request.get_json()
        
        success = db.update_user(
            user_id, 
            username=data.get('username'),
            email=data.get('email'),
            phone=data.get('phone')
        )
        
        if success:
            return jsonify({'status': 'success', 'message': '用户信息更新成功'})
        else:
            return jsonify({'status': 'error', 'message': '更新失败'}), 400
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@login_required
def delete_user(user_id):
    """删除用户"""
    try:
        success = db.delete_user(user_id)
        if success:
            return jsonify({'status': 'success', 'message': '用户删除成功'})
        else:
            return jsonify({'status': 'error', 'message': '删除失败'}), 400
            
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

# ==================== 统计信息API ====================

@app.route('/api/stats', methods=['GET'])
@login_required
def get_stats():
    """获取系统统计信息"""
    try:
        users_count = len(db.get_all_users())
        students_count = len(db.get_all_students())
        return jsonify({
            'status': 'success',
            'data': {
                'total_users': users_count,
                'total_students': students_count,
                'system_status': '正常运行'
            }
        })
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/docs', methods=['GET'])
def api_docs():
    """API文档"""
    docs = {
        'title': '学生信息管理系统 API 文档',
        'version': '1.0.0',
        'description': '提供学生和用户信息的完整CRUD操作',
        'endpoints': {
            '系统信息': {
                'GET /api/health': '健康检查',
                'GET /api/docs': 'API文档'
            },
            '学生管理': {
                'GET /api/students': '获取所有学生信息',
                'GET /api/students/<id>': '获取单个学生信息',
                'GET /api/students/search': '多条件搜索学生',
                'POST /api/students': '创建学生信息',
                'PUT /api/students/<id>': '更新学生信息',
                'DELETE /api/students/<id>': '删除学生信息'
            },
            '用户管理': {
                'GET /api/users': '获取所有用户信息',
                'GET /api/users/<id>': '获取单个用户信息',
                'POST /api/users': '创建用户',
                'PUT /api/users/<id>': '更新用户信息',
                'DELETE /api/users/<id>': '删除用户'
            },
            '统计信息': {
                'GET /api/stats': '获取系统统计信息'
            }
        },
        'authentication': {
            'method': 'API Key',
            'header': 'X-API-Key',
            'description': '所有需要认证的接口都需要在请求头中提供API密钥'
        }
    }
    return jsonify(docs)

# ==================== 错误处理 ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'status': 'error', 'message': '接口不存在'}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'status': 'error', 'message': '请求方法不被允许'}), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'status': 'error', 'message': '服务器内部错误'}), 500

if __name__ == '__main__':
    print("学生信息管理系统API服务启动中...")
    print("服务地址: http://localhost:5001")
    print("API文档: http://localhost:5001/api/docs")
    print("健康检查: http://localhost:5001/api/health")
    print("\n注意: 所有接口都需要在请求头中提供 X-API-Key")
    
    app.run(debug=True, host='0.0.0.0', port=5001)