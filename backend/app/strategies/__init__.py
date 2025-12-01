from .ma_cross import MACrossStrategy
from .macd import MACDStrategy
from .bollinger import BollingerStrategy
from .rsi import RSIStrategy

# 策略注册表
STRATEGY_REGISTRY = {
    'ma_cross': MACrossStrategy,
    'macd': MACDStrategy,
    'bollinger': BollingerStrategy,
    'rsi': RSIStrategy,
}

__all__ = ['MACrossStrategy', 'MACDStrategy', 'BollingerStrategy', 'RSIStrategy', 'STRATEGY_REGISTRY']
