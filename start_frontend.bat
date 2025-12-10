@echo off
echo ========================================
echo BitTrade 前端启动脚本
echo ========================================
echo.

cd frontend

if not exist node_modules (
    echo 正在安装依赖...
    call npm install
)

echo.
echo 启动前端服务...
echo 访问地址: http://localhost:3088
echo.

call npm run dev
