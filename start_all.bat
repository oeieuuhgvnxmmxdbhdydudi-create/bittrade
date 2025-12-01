@echo off
echo ========================================
echo BitTrade 全栈启动脚本
echo ========================================
echo.

echo 激活虚拟环境...
call venv\Scripts\activate.bat

echo.
echo 正在启动后端服务...
start "BitTrade Backend" cmd /k "call start_backend.bat"

echo 等待后端启动...
timeout /t 5 /nobreak >nul

echo 正在启动前端服务...
start "BitTrade Frontend" cmd /k "call start_frontend.bat"

echo.
echo 系统已启动！
echo 前端地址: http://localhost:5173
echo 后端地址: http://localhost:8000
echo.
pause
