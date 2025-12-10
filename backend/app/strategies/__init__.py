from .ma_cross import MACrossStrategy
from .macd import MACDStrategy
from .bollinger import BollingerStrategy
from .rsi import RSIStrategy
# TEMPORARY: Disabled ML strategy due to Python 3.13 compatibility
# scikit-learn doesn't have prebuilt wheels for Python 3.13 yet
# from .ml_strategy import MLStrategy

# 策略注册表
STRATEGY_REGISTRY = {
    'ma_cross': MACrossStrategy,
    'macd': MACDStrategy,
    'bollinger': BollingerStrategy,
    'rsi': RSIStrategy,
    # 'ml': MLStrategy,  # Disabled temporarily
}

__all__ = ['MACrossStrategy', 'MACDStrategy', 'BollingerStrategy', 'RSIStrategy', 'STRATEGY_REGISTRY']
