from .ma_cross import MACrossStrategy
from .macd import MACDStrategy
from .bollinger import BollingerStrategy
from .rsi import RSIStrategy
from .ml_strategy import MLStrategy

# 策略注册表
STRATEGY_REGISTRY = {
    'ma_cross': MACrossStrategy,
    'macd': MACDStrategy,
    'bollinger': BollingerStrategy,
    'rsi': RSIStrategy,
    'ml': MLStrategy,
}

__all__ = ['MACrossStrategy', 'MACDStrategy', 'BollingerStrategy', 'RSIStrategy', 'MLStrategy', 'STRATEGY_REGISTRY']
