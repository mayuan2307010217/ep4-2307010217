# 实验二：WEB服务应用

## 实验目的
掌握WEB服务开发方法及发布方法

## 实验内容

### 1. 分析学生信息数据库所需的服务功能

通过对学生信息数据库的分析，确定了以下核心服务功能：

#### 用户管理服务
- 用户创建服务
- 用户查询服务（单个、批量）
- 用户更新服务
- 用户删除服务
- 用户登录认证服务

#### 学生信息管理服务
- 学生信息创建服务
- 学生信息查询服务（单个、批量）
- 学生信息更新服务
- 学生信息删除服务
- 学生信息多条件查询服务

#### 统计服务
- 系统统计信息服务
- 数据分布统计服务

### 2. 将所有数据库方法全部编写成web服务方法

基于RESTful架构设计，将所有数据库操作封装为标准的HTTP API服务：

```python
# 用户管理API端点
POST /api/users          # 创建用户
GET /api/users           # 获取所有用户
GET /api/users/{id}      # 获取指定用户
PUT /api/users/{id}      # 更新用户信息
DELETE /api/users/{id}   # 删除用户
POST /api/users/login    # 用户登录认证

# 学生管理API端点
POST /api/students           # 创建学生信息
GET /api/students            # 获取所有学生信息
GET /api/students/{id}       # 获取指定学生信息
PUT /api/students/{id}       # 更新学生信息
DELETE /api/students/{id}    # 删除学生信息
GET /api/students/search      # 多条件查询学生信息

# 统计API端点
GET /api/stats               # 获取系统统计信息
```

### 3. 用户信息增删查改web服务方法实现

#### 创建用户服务
```python
@app.route('/api/users', methods=['POST'])
def create_user_service():
    data = request.get_json()
    user_id = db.create_user(
        data['username'], data['password'], 
        data.get('email'), data.get('phone')
    )
    return success_response({'user_id': user_id}, '用户创建成功')
```

#### 查询用户服务
```python
@app.route('/api/users', methods=['GET'])
def get_users_service():
    users = db.get_all_users()
    # 数据格式化和返回
    return success_response(user_list, '获取用户列表成功')
```

#### 更新用户服务
```python
@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user_service(user_id):
    data = request.get_json()
    success = db.update_user(user_id, data.get('username'), ...)
    return success_response(None, '用户信息更新成功')
```

#### 删除用户服务
```python
@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user_service(user_id):
    success = db.delete_user(user_id)
    return success_response(None, '用户删除成功')
```

### 4. 学生信息增删查改web服务方法实现

学生信息的CRUD操作实现方式与用户管理类似，遵循RESTful设计原则：

- **创建**: `POST /api/students` - 支持完整的字段映射
- **查询**: `GET /api/students` 和 `GET /api/students/{id}` - 支持批量和单个查询
- **更新**: `PUT /api/students/{id}` - 支持部分字段更新
- **删除**: `DELETE /api/students/{id}` - 安全删除验证

### 5. 学生信息多条件查询设计

实现了灵活的多条件查询接口：

```python
@app.route('/api/students/search', methods=['GET'])
def search_students_service():
    # 支持的查询条件
    keyword = request.args.get('keyword', '')
    name = request.args.get('name', '')
    student_number = request.args.get('student_number', '')
    major = request.args.get('major', '')
    grade = request.args.get('grade', '')
    gender = request.args.get('gender', '')
    
    # 智能查询逻辑
    if keyword:
        students = db.search_students(keyword)
    else:
        # 多条件精确匹配
        students = apply_multiple_filters(all_students, filters)
    
    return success_response(student_list, '查询成功')
```

**查询功能特点：**
- 支持关键词模糊搜索
- 支持多字段精确匹配
- 支持条件组合查询
- 返回匹配数量统计

### 6. 基于Web服务的学生信息管理系统

#### Web客户端架构

创建了一个完整的HTML5单页应用(SPA)，包含：

1. **仪表板模块**
   - 系统统计展示
   - 实时数据更新
   - 服务状态监控

2. **用户管理模块**
   - 用户列表展示
   - 用户信息增删改查
   - 表单验证和错误处理

3. **学生管理模块**
   - 学生信息列表
   - 高级搜索功能
   - 数据表格操作

4. **API测试模块**
   - 接口文档展示
   - 自定义API测试
   - 响应结果查看

#### 前端技术特点

- **异步请求**: 使用Fetch API进行异步HTTP请求
- **响应式设计**: 支持多种设备和屏幕尺寸
- **用户体验**: 模态框、加载状态、错误提示
- **数据绑定**: 动态DOM操作和数据渲染

#### 服务集成

```javascript
// API请求封装
async function apiRequest(endpoint, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: { 'Content-Type': 'application/json' }
    };
    
    if (data && (method === 'POST' || method === 'PUT')) {
        options.body = JSON.stringify(data);
    }
    
    const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
    return await response.json();
}
```

## 实验成果

### 1. 完整的RESTful API服务
- **13个API端点**：覆盖所有CRUD操作
- **标准化响应格式**：统一的JSON响应结构
- **错误处理机制**：完善的异常捕获和错误返回

### 2. 现代化Web客户端
- **单页应用架构**：流畅的用户体验
- **模块化设计**：清晰的功能分离
- **实时数据同步**：与后端API无缝集成

### 3. 服务部署能力
- **独立服务端口**：5001端口运行API服务
- **跨域支持**：支持外部客户端访问
- **服务文档**：自动生成的API文档

## 技术架构

```
┌─────────────────┐    HTTP/JSON     ┌─────────────────┐
│   Web客户端     │ ◄──────────────► │   RESTful API   │
│                 │                  │   服务 (5001)    │
│  - HTML5界面    │                  │                 │
│  - JavaScript   │                  │  - Flask框架    │
│  - 异步请求     │                  │  - SQLite数据库 │
└─────────────────┘                  │  - 业务逻辑     │
                                     └─────────────────┘
```

## 运行说明

### 1. 启动API服务
```bash
python api_service.py
# 服务运行在 http://localhost:5001
```

### 2. 访问Web客户端
```bash
# 直接打开HTML文件
file:///c:/path/to/web_client.html

# 或通过Web服务器访问
http://localhost:8080/web_client.html
```

### 3. API接口测试
```bash
# 获取统计信息
GET http://localhost:5001/api/stats

# 获取API文档
GET http://localhost:5001/api/docs

# 创建用户
POST http://localhost:5001/api/users
Content-Type: application/json
{"username": "test", "password": "123456"}
```

## 实验总结

通过本次实验，成功实现了：

1. **完整的Web服务架构**：从数据库到API服务的完整链路
2. **RESTful设计原则**：标准化的API设计和实现
3. **前后端分离架构**：独立的API服务和Web客户端
4. **现代化开发技术**：HTML5、JavaScript、Flask等技术的综合运用
5. **实用功能实现**：完整的学生信息管理功能

该系统具备了生产环境部署的基础架构，可以作为更复杂应用的开发模板。