#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
学生信息管理系统 - 一键启动脚本
"""

import os
import sys
import time
import threading
import webbrowser
from database_setup import create_database

def print_banner():
    """打印启动横幅"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║           学生信息管理系统 - 实验三项目                     ║
    ║                                                              ║
    ║    功能：用户管理 + 学生信息管理 + 多条件搜索 + GridView     ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    print(banner)

def check_dependencies():
    """检查依赖包"""
    print("🔍 检查系统依赖...")
    required_packages = ['flask', 'flask_cors']
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package} 已安装")
        except ImportError:
            missing_packages.append(package)
            print(f"❌ {package} 未安装")
    
    if missing_packages:
        print(f"\n⚠️  请安装缺失的依赖包：")
        for package in missing_packages:
            print(f"   pip install {package}")
        return False
    
    print("✅ 所有依赖检查通过\n")
    return True

def setup_database():
    """初始化数据库"""
    print("🗄️  初始化数据库...")
    try:
        create_database()
        print("✅ 数据库初始化成功\n")
        return True
    except Exception as e:
        print(f"❌ 数据库初始化失败: {e}\n")
        return False

def start_web_server():
    """启动Web服务器"""
    print("🚀 启动Web服务器 (端口 5000)...")
    try:
        from app import app
        app.run(debug=False, host='0.0.0.0', port=5000)
    except Exception as e:
        print(f"❌ Web服务器启动失败: {e}")

def start_api_server():
    """启动API服务器"""
    print("🚀 启动API服务器 (端口 5001)...")
    try:
        from student_api_server import app as api_app
        api_app.run(debug=False, host='0.0.0.0', port=5001)
    except Exception as e:
        print(f"❌ API服务器启动失败: {e}")

def open_browser():
    """打开浏览器"""
    print("🌐 正在打开浏览器...")
    time.sleep(3)  # 等待服务器启动
    
    # 打开Web应用
    webbrowser.open('http://localhost:5000')
    time.sleep(1)
    
    # 打开Web客户端
    if os.path.exists('web_client.html'):
        web_client_path = os.path.abspath('web_client.html')
        webbrowser.open(f'file://{web_client_path}')
        time.sleep(1)
    
    # 打开API文档
    webbrowser.open('http://localhost:5001/api/docs')

def main():
    """主函数"""
    print_banner()
    
    # 检查依赖
    if not check_dependencies():
        input("\n按回车键退出...")
        return
    
    # 初始化数据库
    if not setup_database():
        input("\n按回车键退出...")
        return
    
    print("=" * 60)
    print("📋 系统服务地址：")
    print("   🔗 Web应用: http://localhost:5000")
    print("   🔗 API服务: http://localhost:5001")
    print("   🔗 API文档: http://localhost:5001/api/docs")
    print("   🔗 Web客户端: web_client.html")
    print("=" * 60)
    
    print("\n⚠️  注意事项：")
    print("   1. 请确保端口5000和5001未被占用")
    print("   2. 系统将自动打开浏览器")
    print("   3. 按Ctrl+C可以停止服务")
    print()
    
    # 询问是否启动
    choice = input("🚀 是否启动系统？(y/n): ").lower()
    if choice != 'y':
        print("👋 再见！")
        return
    
    # 启动服务器线程
    print("\n" + "="*60)
    print("🔥 正在启动系统服务...")
    print("="*60)
    
    # 启动Web服务器
    web_thread = threading.Thread(target=start_web_server, daemon=True)
    web_thread.start()
    
    time.sleep(2)  # 等待Web服务器启动
    
    # 启动API服务器
    api_thread = threading.Thread(target=start_api_server, daemon=True)
    api_thread.start()
    
    # 打开浏览器
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    print("\n✅ 系统启动完成！")
    print("💡 提示：按 Ctrl+C 可以停止所有服务\n")
    
    try:
        # 保持主线程运行
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n\n👋 系统已停止运行，再见！")

if __name__ == "__main__":
    main()