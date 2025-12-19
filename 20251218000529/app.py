from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from database import DatabaseManager
import functools

app = Flask(__name__)
app.secret_key = 'student-management-system-2024'  # 生产环境密钥

# 初始化数据库管理器
db = DatabaseManager()

def login_required(f):
    """登录验证装饰器"""
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('请先登录！', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== 路由定义 ====================

@app.route('/')
def index():
    """首页"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """用户登录"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            flash('用户名和密码不能为空！', 'error')
            return render_template('login.html')
        
        result = db.verify_user(username, password)
        if result:
            session['user_id'] = result[0]
            session['username'] = result[1]
            flash('登录成功！', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('用户名或密码错误！', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """用户登出"""
    session.clear()
    flash('已成功登出！', 'success')
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    """用户注册"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        email = request.form.get('email')
        phone = request.form.get('phone')
        
        if not username or not password or not confirm_password:
            flash('用户名和密码不能为空！', 'error')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('两次输入的密码不一致！', 'error')
            return render_template('register.html')
        
        user_id = db.create_user(username, password, email, phone)
        if user_id:
            flash('注册成功！请登录。', 'success')
            return redirect(url_for('login'))
        else:
            flash('用户名已存在！', 'error')
    
    return render_template('register.html')

@app.route('/dashboard')
@login_required
def dashboard():
    """仪表板"""
    user_count = len(db.get_all_users())
    student_count = len(db.get_all_students())
    return render_template('dashboard.html', user_count=user_count, student_count=student_count)

# ==================== 用户管理路由 ====================

@app.route('/users')
@login_required
def users():
    """用户列表"""
    users_list = db.get_all_users()
    return render_template('users.html', users=users_list)

@app.route('/users/create', methods=['GET', 'POST'])
@login_required
def create_user():
    """创建用户"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        email = request.form.get('email')
        phone = request.form.get('phone')
        
        if not username or not password:
            flash('用户名和密码不能为空！', 'error')
            return render_template('user_form.html', action='create')
        
        user_id = db.create_user(username, password, email, phone)
        if user_id:
            flash('用户创建成功！', 'success')
            return redirect(url_for('users'))
        else:
            flash('用户名已存在！', 'error')
    
    return render_template('user_form.html', action='create')

@app.route('/users/edit/<int:user_id>', methods=['GET', 'POST'])
@login_required
def edit_user(user_id):
    """编辑用户"""
    user = db.get_user(user_id=user_id)
    if not user:
        flash('用户不存在！', 'error')
        return redirect(url_for('users'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        phone = request.form.get('phone')
        
        success = db.update_user(user_id, username, email, phone)
        if success:
            flash('用户信息更新成功！', 'success')
            return redirect(url_for('users'))
        else:
            flash('更新失败，用户名可能已存在！', 'error')
    
    return render_template('user_form.html', action='edit', user=user)

@app.route('/users/delete/<int:user_id>')
@login_required
def delete_user(user_id):
    """删除用户"""
    success = db.delete_user(user_id)
    if success:
        flash('用户删除成功！', 'success')
    else:
        flash('删除失败！', 'error')
    return redirect(url_for('users'))

# ==================== 学生信息管理路由 ====================

@app.route('/students')
@login_required
def students():
    """学生列表GridView"""
    # 获取搜索参数
    name = request.args.get('name')
    student_number = request.args.get('student_number')
    gender = request.args.get('gender')
    major = request.args.get('major')
    grade = request.args.get('grade')
    class_name = request.args.get('class_name')
    
    # 如果有搜索条件，使用高级搜索
    if any([name, student_number, gender, major, grade, class_name]):
        students_list = db.search_students_advanced(
            name=name, student_number=student_number, gender=gender,
            major=major, grade=grade, class_name=class_name
        )
    else:
        students_list = db.get_all_students()
    
    # 获取用户列表用于表单
    users_list = db.get_all_users()
    
    return render_template('students_gridview.html', students=students_list, users=users_list)

@app.route('/students/create', methods=['GET', 'POST'])
@login_required
def create_student():
    """创建学生信息"""
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        student_number = request.form.get('student_number')
        name = request.form.get('name')
        gender = request.form.get('gender')
        birthday = request.form.get('birthday')
        major = request.form.get('major')
        grade = request.form.get('grade')
        class_name = request.form.get('class')
        address = request.form.get('address')
        photo_url = request.form.get('photo_url')
        photo_url = request.form.get('photo_url')
        
        if not user_id or not student_number or not name:
            flash('学号和姓名不能为空！', 'error')
            users_list = db.get_all_users()
            return render_template('student_form.html', action='create', users=users_list)
        
        student_id = db.create_student(user_id, student_number, name, gender, 
                                     birthday, major, grade, class_name, address, photo_url)
        if student_id:
            flash('学生信息创建成功！', 'success')
            return redirect(url_for('students'))
        else:
            flash('学号已存在！', 'error')
    
    users_list = db.get_all_users()
    return render_template('student_form.html', action='create', users=users_list)

@app.route('/students/edit/<int:student_id>', methods=['GET', 'POST'])
@login_required
def edit_student(student_id):
    """编辑学生信息"""
    student = db.get_student(student_id=student_id)
    if not student:
        flash('学生不存在！', 'error')
        return redirect(url_for('students'))
    
    if request.method == 'POST':
        user_id = request.form.get('user_id')
        student_number = request.form.get('student_number')
        name = request.form.get('name')
        gender = request.form.get('gender')
        birthday = request.form.get('birthday')
        major = request.form.get('major')
        grade = request.form.get('grade')
        class_name = request.form.get('class')
        address = request.form.get('address')
        photo_url = request.form.get('photo_url')
        
        success = db.update_student(student_id, user_id=user_id, student_number=student_number,
                                  name=name, gender=gender, birthday=birthday, major=major,
                                  grade=grade, class_name=class_name, address=address, photo_url=photo_url)
        if success:
            flash('学生信息更新成功！', 'success')
            return redirect(url_for('students'))
        else:
            flash('更新失败！', 'error')
    
    users_list = db.get_all_users()
    return render_template('student_form.html', action='edit', student=student, users=users_list)

@app.route('/students/delete/<int:student_id>')
@login_required
def delete_student(student_id):
    """删除学生信息"""
    success = db.delete_student(student_id)
    if success:
        flash('学生信息删除成功！', 'success')
    else:
        flash('删除失败！', 'error')
    return redirect(url_for('students'))

@app.route('/students/search')
@login_required
def search_students():
    """搜索学生"""
    keyword = request.args.get('q', '')
    if keyword:
        students_list = db.search_students(keyword)
    else:
        students_list = []
    
    return render_template('students.html', students=students_list, search_keyword=keyword)

# ==================== API接口 ====================

@app.route('/api/students')
@login_required
def api_students():
    """获取所有学生信息"""
    students_list = db.get_all_students()
    return jsonify({'status': 'success', 'data': students_list})

@app.route('/api/students/search')
@login_required
def api_students_search():
    """学生多条件搜索API"""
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

@app.route('/api/students/<int:student_id>')
@login_required
def api_get_student(student_id):
    """获取单个学生信息"""
    student = db.get_student(student_id=student_id)
    if student:
        return jsonify({'status': 'success', 'data': student})
    else:
        return jsonify({'status': 'error', 'message': '学生不存在'}), 404

@app.route('/api/students', methods=['POST'])
@login_required
def api_create_student():
    """创建学生信息"""
    data = request.get_json()
    
    try:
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
            return jsonify({'status': 'success', 'message': '学生创建成功', 'student_id': student_id})
        else:
            return jsonify({'status': 'error', 'message': '学号已存在'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/students/<int:student_id>', methods=['PUT'])
@login_required
def api_update_student(student_id):
    """更新学生信息"""
    data = request.get_json()
    
    try:
        success = db.update_student(student_id, **data)
        if success:
            return jsonify({'status': 'success', 'message': '学生信息更新成功'})
        else:
            return jsonify({'status': 'error', 'message': '更新失败'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/students/<int:student_id>', methods=['DELETE'])
@login_required
def api_delete_student(student_id):
    """删除学生信息"""
    try:
        success = db.delete_student(student_id)
        if success:
            return jsonify({'status': 'success', 'message': '学生删除成功'})
        else:
            return jsonify({'status': 'error', 'message': '删除失败'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/users')
@login_required
def api_users():
    """获取所有用户信息"""
    users_list = db.get_all_users()
    return jsonify({'status': 'success', 'data': users_list})

@app.route('/api/users/<int:user_id>')
@login_required
def api_get_user(user_id):
    """获取单个用户信息"""
    user = db.get_user(user_id=user_id)
    if user:
        return jsonify({'status': 'success', 'data': user})
    else:
        return jsonify({'status': 'error', 'message': '用户不存在'}), 404

@app.route('/api/users', methods=['POST'])
@login_required
def api_create_user():
    """创建用户"""
    data = request.get_json()
    
    try:
        user_id = db.create_user(
            username=data.get('username'),
            password=data.get('password'),
            email=data.get('email'),
            phone=data.get('phone')
        )
        if user_id:
            return jsonify({'status': 'success', 'message': '用户创建成功', 'user_id': user_id})
        else:
            return jsonify({'status': 'error', 'message': '用户名已存在'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['PUT'])
@login_required
def api_update_user(user_id):
    """更新用户信息"""
    data = request.get_json()
    
    try:
        success = db.update_user(user_id, 
                                username=data.get('username'),
                                email=data.get('email'),
                                phone=data.get('phone'))
        if success:
            return jsonify({'status': 'success', 'message': '用户信息更新成功'})
        else:
            return jsonify({'status': 'error', 'message': '更新失败'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@login_required
def api_delete_user(user_id):
    """删除用户"""
    try:
        success = db.delete_user(user_id)
        if success:
            return jsonify({'status': 'success', 'message': '用户删除成功'})
        else:
            return jsonify({'status': 'error', 'message': '删除失败'}), 400
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/stats')
@login_required
def api_stats():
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

# ==================== 课程管理路由 ====================

@app.route('/courses')
@login_required
def courses():
    """课程列表"""
    courses_list = db.get_all_courses()
    return render_template('courses.html', courses=courses_list)

@app.route('/courses/detail/<int:course_id>')
@login_required
def course_detail(course_id):
    """课程详情"""
    course_details = db.get_course_details(course_id)
    if not course_details:
        flash('课程不存在！', 'error')
        return redirect(url_for('courses'))
    
    statistics = db.get_course_statistics(course_id)
    
    return render_template('course_detail.html', 
                         course_info=course_details['course_info'],
                         students=course_details['students'],
                         statistics=statistics)

@app.route('/courses/create', methods=['GET', 'POST'])
@login_required
def create_course():
    """创建课程"""
    if request.method == 'POST':
        course_code = request.form.get('course_code')
        course_name = request.form.get('course_name')
        credit = request.form.get('credit', type=int)
        course_type = request.form.get('course_type')
        description = request.form.get('description')
        teacher = request.form.get('teacher')
        classroom = request.form.get('classroom')
        schedule = request.form.get('schedule')
        
        if not course_code or not course_name:
            flash('课程代码和课程名称不能为空！', 'error')
            return render_template('course_form.html', action='create')
        
        course_id = db.create_course(course_code, course_name, credit, course_type, 
                                   description, teacher, classroom, schedule)
        if course_id:
            flash('课程创建成功！', 'success')
            return redirect(url_for('courses'))
        else:
            flash('课程代码已存在！', 'error')
    
    return render_template('course_form.html', action='create')

@app.route('/courses/edit/<int:course_id>', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    """编辑课程"""
    course = db.get_course(course_id=course_id)
    if not course:
        flash('课程不存在！', 'error')
        return redirect(url_for('courses'))
    
    if request.method == 'POST':
        course_code = request.form.get('course_code')
        course_name = request.form.get('course_name')
        credit = request.form.get('credit', type=int)
        course_type = request.form.get('course_type')
        description = request.form.get('description')
        
        success = db.update_course(course_id, course_code=course_code, course_name=course_name,
                                credit=credit, course_type=course_type, description=description)
        if success:
            flash('课程信息更新成功！', 'success')
            return redirect(url_for('courses'))
        else:
            flash('更新失败，课程代码可能已存在！', 'error')
    
    return render_template('course_form.html', action='edit', course=course)

@app.route('/courses/delete/<int:course_id>')
@login_required
def delete_course(course_id):
    """删除课程"""
    success = db.delete_course(course_id)
    if success:
        flash('课程删除成功！', 'success')
    else:
        flash('删除失败！', 'error')
    return redirect(url_for('courses'))

# ==================== 成绩管理路由 ====================

@app.route('/scores')
@login_required
def scores():
    """成绩列表"""
    scores_list = db.get_all_scores()
    students_list = db.get_all_students()
    courses_list = db.get_all_courses()
    
    # 初始化搜索条件
    search_criteria = {
        'student_name': '',
        'student_number': '',
        'course_name': '',
        'course_code': '',
        'academic_year': '',
        'semester': '',
        'exam_type': '',
        'min_score': '',
        'max_score': ''
    }
    
    return render_template('scores.html', scores=scores_list, students=students_list, 
                         courses=courses_list, search_criteria=search_criteria)

@app.route('/scores/create', methods=['GET', 'POST'])
@login_required
def create_score():
    """创建成绩"""
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        course_id = request.form.get('course_id')
        score = request.form.get('score', type=float)
        semester = request.form.get('semester')
        academic_year = request.form.get('academic_year')
        exam_type = request.form.get('exam_type')
        remarks = request.form.get('remarks')
        
        if not student_id or not course_id or score is None:
            flash('学生、课程和成绩不能为空！', 'error')
            students_list = db.get_all_students()
            courses_list = db.get_all_courses()
            return render_template('score_form.html', action='create', 
                              students=students_list, courses=courses_list)
        
        score_id = db.create_score(student_id, course_id, score, semester, academic_year, exam_type, remarks)
        if score_id:
            flash('成绩录入成功！', 'success')
            return redirect(url_for('scores'))
        else:
            flash('该学生此课程成绩已存在！', 'error')
    
    students_list = db.get_all_students()
    courses_list = db.get_all_courses()
    return render_template('score_form.html', action='create', students=students_list, courses=courses_list)

@app.route('/scores/edit/<int:score_id>', methods=['GET', 'POST'])
@login_required
def edit_score(score_id):
    """编辑成绩"""
    score = db.get_score(score_id=score_id)
    if not score:
        flash('成绩记录不存在！', 'error')
        return redirect(url_for('scores'))
    
    if request.method == 'POST':
        student_id = request.form.get('student_id')
        course_id = request.form.get('course_id')
        score_value = request.form.get('score', type=float)
        semester = request.form.get('semester')
        academic_year = request.form.get('academic_year')
        exam_type = request.form.get('exam_type')
        remarks = request.form.get('remarks')
        
        success = db.update_score(score_id, student_id=student_id, course_id=course_id,
                                score=score_value, semester=semester, academic_year=academic_year,
                                exam_type=exam_type, remarks=remarks)
        if success:
            flash('成绩信息更新成功！', 'success')
            return redirect(url_for('scores'))
        else:
            flash('更新失败！', 'error')
    
    students_list = db.get_all_students()
    courses_list = db.get_all_courses()
    return render_template('score_form.html', action='edit', score=score, 
                          students=students_list, courses=courses_list)

@app.route('/scores/delete/<int:score_id>')
@login_required
def delete_score(score_id):
    """删除成绩"""
    success = db.delete_score(score_id)
    if success:
        flash('成绩删除成功！', 'success')
    else:
        flash('删除失败！', 'error')
    return redirect(url_for('scores'))

@app.route('/scores/search')
@login_required
def search_scores():
    """搜索成绩"""
    criteria = {
        'student_name': request.args.get('student_name'),
        'student_number': request.args.get('student_number'),
        'course_name': request.args.get('course_name'),
        'course_code': request.args.get('course_code'),
        'academic_year': request.args.get('academic_year'),
        'semester': request.args.get('semester'),
        'exam_type': request.args.get('exam_type'),
        'min_score': request.args.get('min_score', type=float) if request.args.get('min_score') else None,
        'max_score': request.args.get('max_score', type=float) if request.args.get('max_score') else None
    }
    
    # 移除空值
    criteria = {k: v for k, v in criteria.items() if v is not None and v != ''}
    
    if criteria:
        scores_list = db.search_scores(**criteria)
    else:
        scores_list = []
    
    students_list = db.get_all_students()
    courses_list = db.get_all_courses()
    return render_template('scores.html', scores=scores_list, students=students_list, 
                         courses=courses_list, search_criteria=criteria)

# ==================== 成绩分析路由 ====================

@app.route('/analytics')
@login_required
def analytics():
    """成绩分析"""
    students_list = db.get_all_students()
    courses_list = db.get_all_courses()
    return render_template('analytics.html', students=students_list, courses=courses_list)

@app.route('/analytics/score_distribution')
@login_required
def score_distribution():
    """成绩分布分析"""
    course_id = request.args.get('course_id', type=int)
    academic_year = request.args.get('academic_year')
    semester = request.args.get('semester')
    
    distribution = db.get_grade_distribution(course_id, academic_year, semester)
    return jsonify(distribution)

@app.route('/analytics/statistics')
@login_required
def score_statistics():
    """成绩统计"""
    course_id = request.args.get('course_id', type=int)
    academic_year = request.args.get('academic_year')
    semester = request.args.get('semester')
    
    stats = db.get_score_statistics(course_id, academic_year, semester)
    if stats:
        return jsonify({
            'total_count': stats[0],
            'avg_score': round(stats[1], 2) if stats[1] else 0,
            'max_score': stats[2] if stats[2] else 0,
            'min_score': stats[3] if stats[3] else 0,
            'excellent_count': stats[4] if stats[4] else 0,
            'good_count': stats[5] if stats[5] else 0,
            'medium_count': stats[6] if stats[6] else 0,
            'pass_count': stats[7] if stats[7] else 0,
            'fail_count': stats[8] if stats[8] else 0
        })
    else:
        return jsonify({})

@app.route('/analytics/student_gpa/<int:student_id>')
@login_required
def student_gpa(student_id):
    """学生GPA计算"""
    academic_year = request.args.get('academic_year')
    gpa_info = db.get_student_gpa(student_id, academic_year)
    
    if gpa_info:
        return jsonify({
            'gpa': round(gpa_info[0], 2) if gpa_info[0] else 0,
            'weighted_gpa': round(gpa_info[1], 2) if gpa_info[1] else 0,
            'total_credits': gpa_info[2] if gpa_info[2] else 0
        })
    else:
        return jsonify({'gpa': 0, 'weighted_gpa': 0, 'total_credits': 0})

@app.route('/api/docs')
@login_required
def api_docs():
    """API文档"""
    docs = {
        'endpoints': {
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
            '课程管理': {
                'GET /api/courses': '获取所有课程信息',
                'GET /api/courses/<id>': '获取单个课程信息',
                'POST /api/courses': '创建课程',
                'PUT /api/courses/<id>': '更新课程信息',
                'DELETE /api/courses/<id>': '删除课程'
            },
            '成绩管理': {
                'GET /api/scores': '获取所有成绩信息',
                'GET /api/scores/<id>': '获取单个成绩信息',
                'POST /api/scores': '录入成绩',
                'PUT /api/scores/<id>': '更新成绩信息',
                'DELETE /api/scores/<id>': '删除成绩'
            },
            '成绩分析': {
                'GET /api/analytics/distribution': '成绩分布分析',
                'GET /api/analytics/statistics': '成绩统计',
                'GET /api/analytics/gpa/<student_id>': '学生GPA计算'
            },
            '统计信息': {
                'GET /api/stats': '获取系统统计信息'
            }
        }
    }
    return jsonify(docs)

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)