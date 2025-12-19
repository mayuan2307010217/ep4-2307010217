@echo off
echo ============================================
echo 学生信息管理系统启动脚本
echo ============================================
echo.

echo 1. 检查Python环境...
python --version
if %errorlevel% neq 0 (
    echo Python未找到，请先安装Python
    pause
    exit /b 1
)

echo.
echo 2. 检查依赖包...
python -c "import flask, flask_cors" 2>nul
if %errorlevel% neq 0 (
    echo 安装依赖包...
    pip install flask flask-cors
)

echo.
echo 3. 初始化数据库...
python database_setup.py

echo.
echo 4. 启动服务...
echo Web应用将在 http://localhost:5000 启动
echo API服务将在 http://localhost:5001 启动
echo.
echo 按Ctrl+C停止服务
echo.

start "API Server" cmd /k "python student_api_server.py"
timeout /t 2 /nobreak > nul
start "Web Server" cmd /k "python app.py"

echo.
echo 服务启动中...
timeout /t 5 /nobreak > nul

echo.
echo 测试服务连接...
echo.
echo Web应用: http://localhost:5000
echo API文档: http://localhost:5001/api/docs
echo.

timeout /t 2 /nobreak > nul
start http://localhost:5000
start http://localhost:5001/api/docs

echo 服务已启动，按任意键退出此脚本...
pause > nul