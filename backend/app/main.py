from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .config import CORS_ORIGINS, API_V1_PREFIX
from .database import init_db
from .api import data_router, strategy_router, backtest_router

# 创建FastAPI应用
app = FastAPI(
    title="BitTrade API",
    description="A股量化交易回测系统API",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(data_router, prefix=API_V1_PREFIX)
app.include_router(strategy_router, prefix=API_V1_PREFIX)
app.include_router(backtest_router, prefix=API_V1_PREFIX)


@app.on_event("startup")
def on_startup():
    """应用启动时初始化数据库"""
    init_db()
    print("数据库初始化完成")


@app.get("/")
def root():
    """根路径"""
    return {
        "message": "BitTrade API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
