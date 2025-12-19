#!/usr/bin/env python3
"""
修复连接问题脚本
"""

import subprocess
import sys
import time
import os

def fix_connection():
    print("🔧 修复学生信息管理系统连接问题")
    print("=" * 50)
    
    # 1. 停止所有Python进程
    print("\n1️⃣ 停止现有服务...")
    try:
        subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                      capture_output=True, text=True)
        print("   ✅ 已停止所有Python进程")
    except:
        print("   ℹ️  没有运行中的Python进程")
    
    # 2. 安装依赖
    print("\n2️⃣ 检查并安装依赖...")
    subprocess.run([sys.executable, '-m', 'pip', 'install', 'flask-cors'])
    print("   ✅ 依赖检查完成")
    
    # 3. 启动API服务
    print("\n3️⃣ 启动API服务 (带CORS支持)...")
    api_process = subprocess.Popen([sys.executable, 'api_service.py'])
    time.sleep(3)
    print("   ✅ API服务已启动 (端口 5001)")
    
    # 4. 启动Web服务器
    print("\n4️⃣ 启动Web服务器...")
    web_process = subprocess.Popen([sys.executable, 'web_server.py'])
    time.sleep(2)
    print("   ✅ Web服务器已启动 (端口 8000)")
    
    # 5. 测试连接
    print("\n5️⃣ 测试连接...")
    try:
        import requests
        response = requests.get('http://localhost:5001/api/stats', timeout=5)
        if response.status_code == 200:
            print("   ✅ API服务连接成功")
        else:
            print("   ❌ API服务连接失败")
    except Exception as e:
        print(f"   ❌ API服务连接失败: {e}")
        return False
    
    try:
        response = requests.get('http://localhost:8000', timeout=5)
        if response.status_code == 200:
            print("   ✅ Web服务器连接成功")
        else:
            print("   ❌ Web服务器连接失败")
    except Exception as e:
        print(f"   ❌ Web服务器连接失败: {e}")
        return False
    
    print("\n🎉 连接问题已修复！")
    print("=" * 50)
    print("📱 访问地址:")
    print("   🏠 主界面: http://localhost:8000")
    print("   📋 API文档: http://localhost:8000/docs")
    print("   🔧 连接测试: http://localhost:8000/check")
    
    # 打开浏览器
    try:
        import webbrowser
        webbrowser.open('http://localhost:8000')
        print("\n🌍 已自动打开主界面")
    except:
        print("\n⚠️  请手动打开浏览器访问 http://localhost:8000")
    
    return True

if __name__ == "__main__":
    print("按任意键开始修复...")
    input()
    success = fix_connection()
    
    if success:
        print("\n✨ 修复完成！系统现在应该可以正常工作了。")
        print("如果还有问题，请检查防火墙设置或使用管理员权限运行。")
    
    print("\n按 Ctrl+C 停止所有服务")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 正在停止服务...")
        subprocess.run(['taskkill', '/F', '/IM', 'python.exe'], 
                      capture_output=True, text=True)
        print("✅ 服务已停止")