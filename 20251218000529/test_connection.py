#!/usr/bin/env python3
"""
连接测试脚本
"""

import requests
import json
import time

def test_connection():
    print("🔍 测试服务连接状态...")
    print("=" * 40)
    
    # 测试API服务
    try:
        print("📡 测试API服务 (http://localhost:5001)...")
        response = requests.get('http://localhost:5001/api/stats', timeout=5)
        if response.status_code == 200:
            print("✅ API服务连接成功")
            data = response.json()
            if data.get('status') == 'success':
                print(f"   📊 总用户数: {data['data'].get('total_users', 0)}")
                print(f"   🎓 总学生数: {data['data'].get('total_students', 0)}")
        else:
            print(f"❌ API服务响应异常: {response.status_code}")
    except Exception as e:
        print(f"❌ API服务连接失败: {e}")
        print("   请运行: python api_service.py")
        return False
    
    # 测试Web服务器
    try:
        print("\n🌐 测试Web服务器 (http://localhost:8000)...")
        response = requests.get('http://localhost:8000', timeout=5)
        if response.status_code == 200:
            print("✅ Web服务器连接成功")
        else:
            print(f"❌ Web服务器响应异常: {response.status_code}")
    except Exception as e:
        print(f"❌ Web服务器连接失败: {e}")
        print("   请运行: python web_server.py")
        return False
    
    print("\n🎉 所有服务运行正常！")
    print("📱 请访问: http://localhost:8000")
    return True

def show_status():
    print("\n📋 当前运行状态:")
    print("   API服务: http://localhost:5001")
    print("   Web服务: http://localhost:8000")
    print("\n🔧 如果连接失败，请尝试:")
    print("   1. 运行: 启动系统.bat")
    print("   2. 或手动启动:")
    print("      python api_service.py")
    print("      python web_server.py")

if __name__ == "__main__":
    success = test_connection()
    show_status()
    
    if success:
        try:
            import webbrowser
            webbrowser.open('http://localhost:8000')
            print("\n🌍 已尝试打开浏览器...")
        except:
            pass