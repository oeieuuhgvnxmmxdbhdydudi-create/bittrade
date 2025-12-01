from .data import router as data_router
from .strategy import router as strategy_router
from .backtest import router as backtest_router
from .websocket import router as websocket_router
from .compare import router as compare_router

__all__ = ['data_router', 'strategy_router', 'backtest_router', 'websocket_router', 'compare_router']
