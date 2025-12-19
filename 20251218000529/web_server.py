from flask import Flask, send_from_directory
import os

app = Flask(__name__)

# 设置静态文件目录
app.static_folder = '.'

@app.route('/')
def index():
    """主页面 - Web客户端"""
    return send_from_directory('.', 'web_client.html')

@app.route('/check')
def check():
    """服务检查页面"""
    return send_from_directory('.', 'check_service.html')

@app.route('/docs')
def docs():
    """API文档页面"""
    return send_from_directory('.', 'api_docs.html')

if __name__ == '__main__':
    print("🌐 启动Web服务器...")
    print("📱 访问地址:")
    print("   http://localhost:8000 - 主界面")
    print("   http://localhost:8000/check - 服务检查")
    print("   http://localhost:8000/docs - API文档")
    print("")
    print("⚠️  确保API服务在 http://localhost:5001 运行")
    
    app.run(host='0.0.0.0', port=8000, debug=False)