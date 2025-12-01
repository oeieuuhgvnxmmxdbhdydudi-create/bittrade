from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import CORS_ORIGINS, API_V1_PREFIX
from .database import init_db
from .api import data_router, strategy_router, backtest_router, websocket_router, compare_router
from .middleware.error_handler import error_handler_middleware
from .utils.logger import logger

# 创建FastAPI应用
app = FastAPI(
    title="BitTrade API",
    description="A股量化交易回测系统API - 增强版",
    version="2.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加错误处理中间件
app.middleware("http")(error_handler_middleware)

# 注册路由
app.include_router(data_router, prefix=API_V1_PREFIX)
app.include_router(strategy_router, prefix=API_V1_PREFIX)
app.include_router(backtest_router, prefix=API_V1_PREFIX)
app.include_router(websocket_router, prefix=API_V1_PREFIX)
app.include_router(compare_router, prefix=API_V1_PREFIX)


@app.on_event("startup")
def on_startup():
    """应用启动时初始化"""
    init_db()
    logger.info("=" * 50)
    logger.info("BitTrade API 启动成功")
    logger.info("版本: 2.0.0")
    logger.info("数据库初始化完成")
    logger.info("=" * 50)


@app.on_event("shutdown")
def on_shutdown():
    """应用关闭时清理"""
    logger.info("BitTrade API 关闭")


@app.get("/")
def root():
    """根路径"""
    return {
        "message": "BitTrade API - 增强版",
        "version": "2.0.0",
        "features": [
            "多数据源支持",
            "经典策略库",
            "机器学习策略",
            "实时数据推送",
            "多策略对比",
            "风险管理",
            "暗黑模式"
        ],
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """健康检查"""
    return {
        "status": "ok",
        "version": "2.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
