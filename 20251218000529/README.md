# 学生信息管理系统

## 项目概述

这是一个完整的学生信息管理系统，包含两个实验的实现：
- **实验一**：基于Flask的传统Web应用
- **实验二**：基于RESTful API的Web服务架构

实现了用户注册、登录，以及学生信息的增删改查等完整功能。

## 实验内容

### 实验一：注册信息管理
1. 掌握数据库设计方法
2. 掌握网站开发方法
3. 掌握访问数据库方法
4. 掌握网站发布方法

### 实验二：WEB服务应用
1. 掌握WEB服务开发方法及发布方法
2. 针对学生信息数据库，分析所需要的服务功能
3. 将所有数据库方法全部编写成web服务方法
4. 用户信息增删查改web服务方法
5. 学生信息增删查改web服务方法
6. 学生信息多条件查询设计所需的web服务方法
7. 实现学生信息管理，引用web服务方法实现数据库访问

## 技术栈

- **后端框架**: Python Flask
- **数据库**: SQLite
- **前端**: HTML + CSS + Jinja2模板
- **数据库ORM**: 原生SQLite3

## 项目结构

```
student_management/
├── app.py                   # 实验一：Flask主应用文件
├── api_service.py           # 实验二：RESTful API服务
├── web_client.html          # 实验二：Web客户端界面
├── database.py             # 数据库访问类
├── database_setup.py       # 数据库初始化脚本
├── requirements.txt        # 依赖包列表
├── 实验二_WEB服务应用报告.md  # 实验二详细报告
├── templates/              # HTML模板目录（实验一）
│   ├── base.html          # 基础模板
│   ├── index.html         # 首页
│   ├── login.html         # 登录页面
│   ├── register.html      # 注册页面
│   ├── dashboard.html     # 仪表板
│   ├── users.html         # 用户管理页面
│   ├── user_form.html     # 用户表单页面
│   ├── students.html      # 学生管理页面
│   └── student_form.html  # 学生表单页面
└── student_management.db  # SQLite数据库文件
```

## 数据库设计

### 用户信息表 (users)
- user_id: 用户ID（主键）
- username: 用户名（唯一）
- password: 密码（MD5加密）
- email: 邮箱
- phone: 电话
- create_time: 创建时间
- update_time: 更新时间

### 学生信息表 (students)
- student_id: 学生ID（主键）
- user_id: 所属用户ID（外键）
- student_number: 学号（唯一）
- name: 姓名
- gender: 性别
- birthday: 出生日期
- major: 专业
- grade: 年级
- class_name: 班级
- address: 地址
- create_time: 创建时间
- update_time: 更新时间

## 功能模块

### 1. 用户管理
- 用户注册
- 用户登录/登出
- 用户信息增删改查
- 密码加密存储

### 2. 学生信息管理
- 学生信息录入
- 学生信息编辑
- 学生信息删除
- 学生信息查询（支持按姓名、学号、专业搜索）

### 3. 系统功能
- 仪表板统计
- 数据API接口
- 响应式设计
- 用户会话管理

## 安装和运行

### 1. 环境准备
```bash
# 安装Python依赖
pip install -r requirements.txt
```

### 2. 初始化数据库
```bash
python database_setup.py
```

### 3. 启动应用

#### 实验一：传统Web应用
```bash
python app.py
# 访问：http://localhost:5000
```

#### 实验二：Web服务架构
```bash
# 1. 启动API服务
python api_service.py
# 服务运行：http://localhost:5001

# 2. 打开Web客户端
# 直接打开文件：file:///c:/path/to/web_client.html
# 或通过浏览器访问：http://localhost:5001/api/docs 查看API文档
```

### 4. 系统功能对比

| 功能 | 实验一 (传统Web) | 实验二 (Web服务) |
|------|-----------------|------------------|
| 用户注册/登录 | ✅ | ✅ (通过API) |
| 用户管理 | ✅ | ✅ |
| 学生管理 | ✅ | ✅ |
| 多条件查询 | ✅ | ✅ |
| 统计功能 | ✅ | ✅ |
| API接口 | ❌ | ✅ |
| 前后端分离 | ❌ | ✅ |
| 移动端支持 | ❌ | ✅ |

## 使用说明

### 1. 首次使用
1. 访问系统首页
2. 点击"注册"创建管理员账户
3. 使用注册的账户登录系统

### 2. 用户管理
- 登录后进入"用户管理"页面
- 可以添加、编辑、删除用户
- 查看所有用户列表

### 3. 学生管理
- 进入"学生管理"页面
- 添加学生信息，需要先选择所属用户
- 编辑和删除学生信息
- 使用搜索功能快速查找学生

## API接口

### 用户信息API
```
GET /api/users
```
返回所有用户信息（JSON格式）

### 学生信息API
```
GET /api/students
```
返回所有学生信息（JSON格式）

## 安全特性

- 密码使用MD5哈希加密
- 用户会话管理
- 登录验证装饰器
- SQL注入防护（使用参数化查询）

## 部署说明

### 开发环境
```bash
python app.py
```

### 生产环境部署
建议使用WSGI服务器如Gunicorn：
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## 扩展功能建议

1. 添加更多学生信息字段
2. 实现批量导入导出功能
3. 添加用户角色权限管理
4. 实现数据备份恢复功能
5. 添加邮件通知功能
6. 实现图表统计展示

## 注意事项

1. 生产环境请修改Flask密钥
2. 定期备份数据库文件
3. 建议使用更强的密码加密算法
4. 可以根据需要调整数据库结构

## 作者信息

学生信息管理系统实验项目
基于Python Flask开发