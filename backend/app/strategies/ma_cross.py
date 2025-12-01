from typing import Dict, Any, List
import pandas as pd
import numpy as np
from ..core.strategy_base import StrategyBase


class MACrossStrategy(StrategyBase):
    """双均线策略"""
    
    def __init__(self, params: Dict[str, Any] = None):
        default_params = {
            'short_period': 5,   # 短期均线周期
            'long_period': 20,   # 长期均线周期
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
    
    def on_data(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        双均线策略逻辑：
        - 短期均线上穿长期均线：买入信号
        - 短期均线下穿长期均线：卖出信号
        """
        if len(data) < self.params['long_period']:
            return []
        
        # 计算均线
        data['ma_short'] = data['close'].rolling(window=self.params['short_period']).mean()
        data['ma_long'] = data['close'].rolling(window=self.params['long_period']).mean()
        
        signals = []
        
        # 获取最后两个数据点
        if len(data) >= 2:
            prev_short = data['ma_short'].iloc[-2]
            prev_long = data['ma_long'].iloc[-2]
            curr_short = data['ma_short'].iloc[-1]
            curr_long = data['ma_long'].iloc[-1]
            curr_price = data['close'].iloc[-1]
            
            # 金叉：买入
            if prev_short <= prev_long and curr_short > curr_long:
                signals.append({
                    'action': 'buy',
                    'price': curr_price,
                    'volume': 100,  # 默认买入100股
                    'reason': f'金叉：短期均线({self.params["short_period"]})上穿长期均线({self.params["long_period"]})'
                })
            
            # 死叉：卖出
            elif prev_short >= prev_long and curr_short < curr_long:
                if self.positions.get('volume', 0) > 0:
                    signals.append({
                        'action': 'sell',
                        'price': curr_price,
                        'volume': self.positions['volume'],
                        'reason': f'死叉：短期均线({self.params["short_period"]})下穿长期均线({self.params["long_period"]})'
                    })
        
        return signals
    
    def get_params_schema(self) -> Dict[str, Any]:
        """参数schema"""
        return {
            'short_period': {
                'type': 'integer',
                'label': '短期均线周期',
                'default': 5,
                'min': 2,
                'max': 60
            },
            'long_period': {
                'type': 'integer',
                'label': '长期均线周期',
                'default': 20,
                'min': 5,
                'max': 250
            }
        }
