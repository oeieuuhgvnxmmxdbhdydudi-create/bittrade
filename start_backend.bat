@echo off
echo ========================================
echo BitTrade 后端启动脚本
echo ========================================
echo.

echo 激活虚拟环境...
call venv\Scripts\activate.bat

cd backend

echo 检查依赖...
pip show fastapi >nul 2>&1
if errorlevel 1 (
    echo 正在安装依赖...
    pip install -r requirements.txt
)

echo.
echo 启动后端服务...
echo 访问地址: http://localhost:9088
echo API文档: http://localhost:9088/docs
echo.

python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 9088
