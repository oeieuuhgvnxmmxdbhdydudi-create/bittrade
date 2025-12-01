import os
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent.parent

# 数据库配置
DATABASE_PATH = os.path.join(BASE_DIR, "data", "bittrade.db")
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# API配置
API_V1_PREFIX = "/api"

# Tushare配置（需要注册获取token）
TUSHARE_TOKEN = os.getenv("TUSHARE_TOKEN", "")

# 回测配置
DEFAULT_INITIAL_CAPITAL = 100000  # 默认初始资金10万
DEFAULT_COMMISSION = 0.0003       # 默认手续费0.03%
DEFAULT_SLIPPAGE = 0.001          # 默认滑点0.1%

# CORS配置
CORS_ORIGINS = [
    "http://localhost:5173",  # Vite默认端口
    "http://localhost:3000",
    "http://127.0.0.1:5173",
    "http://127.0.0.1:3000",
]
