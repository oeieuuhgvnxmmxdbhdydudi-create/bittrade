from typing import Dict, Any, List
import pandas as pd
import numpy as np
from ..core.strategy_base import StrategyBase


class MACDStrategy(StrategyBase):
    """MACD策略"""
    
    def __init__(self, params: Dict[str, Any] = None):
        default_params = {
            'short_period': 12,  # 快速均线周期
            'long_period': 26,   # 慢速均线周期
            'signal_period': 9,  # 信号线周期
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
    
    def on_data(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        MACD策略逻辑：
        - DIF上穿DEA（金叉）：买入信号
        - DIF下穿DEA（死叉）：卖出信号
        """
        if len(data) < self.params['long_period'] + self.params['signal_period']:
            return []
        
        # 计算EMA
        data['ema_short'] = data['close'].ewm(span=self.params['short_period'], adjust=False).mean()
        data['ema_long'] = data['close'].ewm(span=self.params['long_period'], adjust=False).mean()
        
        # 计算DIF
        data['dif'] = data['ema_short'] - data['ema_long']
        
        # 计算DEA
        data['dea'] = data['dif'].ewm(span=self.params['signal_period'], adjust=False).mean()
        
        # 计算MACD柱
        data['macd'] = (data['dif'] - data['dea']) * 2
        
        signals = []
        
        # 获取最后两个数据点
        if len(data) >= 2:
            prev_dif = data['dif'].iloc[-2]
            prev_dea = data['dea'].iloc[-2]
            curr_dif = data['dif'].iloc[-1]
            curr_dea = data['dea'].iloc[-1]
            curr_price = data['close'].iloc[-1]
            
            # 金叉：买入
            if prev_dif <= prev_dea and curr_dif > curr_dea:
                signals.append({
                    'action': 'buy',
                    'price': curr_price,
                    'volume': 100,  # 默认买入100股
                    'reason': f'MACD金叉：DIF上穿DEA'
                })
            
            # 死叉：卖出
            elif prev_dif >= prev_dea and curr_dif < curr_dea:
                if self.positions.get('volume', 0) > 0:
                    signals.append({
                        'action': 'sell',
                        'price': curr_price,
                        'volume': self.positions['volume'],
                        'reason': f'MACD死叉：DIF下穿DEA'
                    })
        
        return signals
    
    def get_params_schema(self) -> Dict[str, Any]:
        """参数schema"""
        return {
            'short_period': {
                'type': 'integer',
                'label': '快速均线周期',
                'default': 12,
                'min': 2,
                'max': 60
            },
            'long_period': {
                'type': 'integer',
                'label': '慢速均线周期',
                'default': 26,
                'min': 5,
                'max': 250
            },
            'signal_period': {
                'type': 'integer',
                'label': '信号线周期',
                'default': 9,
                'min': 2,
                'max': 60
            }
        }
