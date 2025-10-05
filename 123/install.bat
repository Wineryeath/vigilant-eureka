@echo off
echo 正在安装用户操作监控程序依赖...
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python，请先安装Python 3.6或更高版本
    pause
    exit /b 1
)

echo 安装Python依赖包...
pip install -r requirements.txt

if errorlevel 1 (
    echo 错误: 依赖安装失败
    pause
    exit /b 1
)

echo.
echo 注意: tkinter 是Python标准库，无需单独安装
echo 如果遇到tkinter相关错误，请确保使用Python官方版本

echo.
echo 安装完成！
echo 运行程序请执行: python user_activity_monitor.py
echo.
pause
