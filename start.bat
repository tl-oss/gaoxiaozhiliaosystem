@echo off
chcp 65001
echo ================================================
echo        高校资料管理系统 - 启动脚本
echo ================================================
echo.
echo [1/3] 检查虚拟环境...
if not exist "venv\Scripts\activate.bat" (
    echo 虚拟环境不存在，正在创建...
    python -m venv venv
    echo 虚拟环境创建完成！
)

echo.
echo [2/3] 激活虚拟环境并安装依赖...
call venv\Scripts\activate.bat
pip install -r requirements.txt

echo.
echo [3/3] 初始化数据库...
echo 请确保 MySQL 服务已启动，密码为: 111111
echo.
set /p init_db="是否需要初始化数据库？(首次运行请输入 y，已初始化请输入 n): "
if /i "%init_db%"=="y" (
    python database_init.py
)

echo.
echo ================================================
echo 启动服务器...
echo 访问地址: http://localhost:5000
echo ================================================
echo.
echo 默认账号:
echo 管理员: admin / admin123
echo 普通用户: user01 / user123
echo ================================================
echo.

python app.py

pause
