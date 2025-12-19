#!/usr/bin/env python3
"""
API测试脚本 - 验证所有RESTful API端点
"""

import requests
import json
import time

# API基础URL
BASE_URL = "http://localhost:5001/api"

def test_api_endpoint(method, endpoint, data=None, expected_status=200):
    """测试单个API端点"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        elif method == "PUT":
            response = requests.put(url, json=data)
        elif method == "DELETE":
            response = requests.delete(url)
        
        print(f"{method} {endpoint}")
        print(f"状态码: {response.status_code}")
        
        if response.status_code == expected_status:
            print("✅ 成功")
            try:
                result = response.json()
                if 'data' in result:
                    print(f"响应数据: {json.dumps(result['data'], ensure_ascii=False, indent=2)[:200]}...")
                else:
                    print(f"响应: {json.dumps(result, ensure_ascii=False, indent=2)[:200]}...")
            except:
                print(f"响应: {response.text[:200]}...")
        else:
            print("❌ 失败")
            print(f"错误信息: {response.text}")
        
        print("-" * 50)
        return response.status_code == expected_status
        
    except Exception as e:
        print(f"❌ 请求失败: {e}")
        print("-" * 50)
        return False

def main():
    print("🚀 开始测试学生信息管理系统API服务")
    print("=" * 60)
    
    # 测试API文档接口
    print("\n📖 测试API文档接口")
    test_api_endpoint("GET", "/docs")
    
    # 测试统计接口
    print("\n📊 测试统计接口")
    test_api_endpoint("GET", "/stats")
    
    # 测试用户管理
    print("\n👥 测试用户管理接口")
    
    # 创建测试用户
    test_user_data = {
        "username": "testuser_" + str(int(time.time())),
        "password": "123456",
        "email": "test@example.com",
        "phone": "13800138000"
    }
    user_result = test_api_endpoint("POST", "/users", test_user_data, 200)
    
    # 获取用户列表
    test_api_endpoint("GET", "/users")
    
    # 测试学生管理
    print("\n🎓 测试学生管理接口")
    
    # 先获取用户ID用于创建学生
    try:
        users_response = requests.get(f"{BASE_URL}/users")
        if users_response.status_code == 200:
            users = users_response.json().get('data', [])
            if users:
                user_id = users[0]['user_id']
                
                # 创建测试学生
                test_student_data = {
                    "user_id": user_id,
                    "student_number": "STU" + str(int(time.time())),
                    "name": "测试学生",
                    "gender": "男",
                    "major": "计算机科学",
                    "grade": "2023",
                    "class_name": "计科1班",
                    "address": "北京市海淀区"
                }
                student_result = test_api_endpoint("POST", "/students", test_student_data, 200)
                
                # 获取学生列表
                test_api_endpoint("GET", "/students")
                
                # 测试搜索
                test_api_endpoint("GET", "/students/search?keyword=计算机")
                test_api_endpoint("GET", "/students/search?major=计算机科学")
                test_api_endpoint("GET", "/students/search?grade=2023")
    
    except Exception as e:
        print(f"学生测试跳过: {e}")
    
    print("\n✨ API测试完成！")
    print("\n📋 可用的API端点:")
    print("用户管理:")
    print("  POST   /api/users        - 创建用户")
    print("  GET    /api/users        - 获取所有用户")
    print("  GET    /api/users/{id}   - 获取指定用户")
    print("  PUT    /api/users/{id}   - 更新用户")
    print("  DELETE /api/users/{id}   - 删除用户")
    print("  POST   /api/users/login  - 用户登录")
    print()
    print("学生管理:")
    print("  POST   /api/students        - 创建学生")
    print("  GET    /api/students        - 获取所有学生")
    print("  GET    /api/students/{id}   - 获取指定学生")
    print("  PUT    /api/students/{id}   - 更新学生")
    print("  DELETE /api/students/{id}   - 删除学生")
    print("  GET    /api/students/search  - 搜索学生")
    print()
    print("统计服务:")
    print("  GET    /api/stats       - 获取统计信息")
    print("  GET    /api/docs        - 获取API文档")
    print()
    print("🌐 访问地址:")
    print("  API服务: http://localhost:5001")
    print("  Web客户端: 直接打开 web_client.html 文件")

if __name__ == "__main__":
    main()