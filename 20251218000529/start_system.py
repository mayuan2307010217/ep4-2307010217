#!/usr/bin/env python3
"""
学生信息管理系统启动脚本
自动启动API服务和Web服务器
"""

import subprocess
import time
import sys
import os
import webbrowser

def start_services():
    print("🚀 启动学生信息管理系统...")
    print("=" * 50)
    
    # 检查数据库是否存在
    if not os.path.exists('student_management.db'):
        print("📊 初始化数据库...")
        subprocess.run([sys.executable, 'database_setup.py'])
    
    print("🔧 启动API服务 (端口 5001)...")
    api_process = subprocess.Popen([sys.executable, 'api_service.py'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
    
    # 等待API服务启动
    time.sleep(3)
    
    print("🌐 启动Web服务器 (端口 8000)...")
    web_process = subprocess.Popen([sys.executable, 'web_server.py'], 
                                 stdout=subprocess.PIPE, 
                                 stderr=subprocess.PIPE)
    
    # 等待Web服务器启动
    time.sleep(2)
    
    print("\n✅ 系统启动完成！")
    print("=" * 50)
    print("📱 访问地址:")
    print("   🏠 主界面: http://localhost:8000")
    print("   📋 API文档: http://localhost:8000/docs")
    print("   🔧 服务检查: http://localhost:8000/check")
    print("   🌐 API接口: http://localhost:5001/api")
    print("\n按 Ctrl+C 停止所有服务")
    
    # 自动打开浏览器
    try:
        webbrowser.open('http://localhost:8000')
        print("🌍 已自动打开浏览器")
    except:
        print("⚠️  请手动打开浏览器访问 http://localhost:8000")
    
    try:
        # 等待用户中断
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n🛑 正在停止服务...")
        api_process.terminate()
        web_process.terminate()
        print("✅ 所有服务已停止")

if __name__ == "__main__":
    start_services()