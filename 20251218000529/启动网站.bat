@echo off
echo =====================================
echo   学生成绩信息管理系统启动器
echo =====================================
echo.
echo 正在启动Web服务器...
echo.
echo 本机访问地址: http://localhost:5000
echo 局域网访问地址: http://192.168.3.14:5000
echo.
echo 默认登录账号:
echo   用户名: admin
echo   密码: admin123
echo.
echo 按下任意键开始启动...
pause > nul

cd /d "%~dp0"
python app.py

echo.
echo 服务器已停止，按任意键退出...
pause > nul