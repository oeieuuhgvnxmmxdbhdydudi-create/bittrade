from typing import Dict, Any, List
import pandas as pd
import numpy as np
from ..core.strategy_base import StrategyBase


class RSIStrategy(StrategyBase):
    """RSI策略"""
    
    def __init__(self, params: Dict[str, Any] = None):
        default_params = {
            'period': 14,       # RSI周期
            'overbought': 70,   # 超买阈值
            'oversold': 30      # 超卖阈值
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
    
    def on_data(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        RSI策略逻辑：
        - RSI低于超卖阈值：买入信号
        - RSI高于超买阈值：卖出信号
        """
        if len(data) < self.params['period'] + 1:
            return []
        
        # 计算价格变动
        delta = data['close'].diff()
        
        # 获取上涨和下跌幅度
        up = delta.where(delta > 0, 0)
        down = -delta.where(delta < 0, 0)
        
        # 使用Wilder's Smoothing (alpha = 1/N)
        gain = up.ewm(com=self.params['period'] - 1, adjust=False).mean()
        loss = down.ewm(com=self.params['period'] - 1, adjust=False).mean()
        
        # 计算RS
        rs = gain / loss
        
        # 计算RSI
        data['rsi'] = 100 - (100 / (1 + rs))
        
        signals = []
        
        # 获取最后两个数据点
        if len(data) >= 2:
            curr_rsi = data['rsi'].iloc[-1]
            curr_price = data['close'].iloc[-1]
            
            # 买入：RSI < 超卖阈值
            if curr_rsi < self.params['oversold']:
                 signals.append({
                    'action': 'buy',
                    'price': curr_price,
                    'volume': 100,
                    'reason': f'RSI策略：RSI({curr_rsi:.2f})低于超卖阈值({self.params["oversold"]})'
                })
            
            # 卖出：RSI > 超买阈值
            elif curr_rsi > self.params['overbought']:
                if self.positions.get('volume', 0) > 0:
                    signals.append({
                        'action': 'sell',
                        'price': curr_price,
                        'volume': self.positions['volume'],
                        'reason': f'RSI策略：RSI({curr_rsi:.2f})高于超买阈值({self.params["overbought"]})'
                    })
        
        return signals
    
    def get_params_schema(self) -> Dict[str, Any]:
        """参数schema"""
        return {
            'period': {
                'type': 'integer',
                'label': 'RSI周期',
                'default': 14,
                'min': 2,
                'max': 60
            },
            'overbought': {
                'type': 'integer',
                'label': '超买阈值',
                'default': 70,
                'min': 50,
                'max': 100
            },
            'oversold': {
                'type': 'integer',
                'label': '超卖阈值',
                'default': 30,
                'min': 0,
                'max': 50
            }
        }
