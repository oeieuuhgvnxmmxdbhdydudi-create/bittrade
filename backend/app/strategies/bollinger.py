from typing import Dict, Any, List
import pandas as pd
import numpy as np
from ..core.strategy_base import StrategyBase


class BollingerStrategy(StrategyBase):
    """布林带策略"""
    
    def __init__(self, params: Dict[str, Any] = None):
        default_params = {
            'period': 20,           # 均线周期
            'std_dev_multiplier': 2 # 标准差倍数
        }
        if params:
            default_params.update(params)
        super().__init__(default_params)
    
    def on_data(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        布林带策略逻辑：
        - 价格跌破下轨：买入信号（超卖）
        - 价格突破上轨：卖出信号（超买）
        """
        if len(data) < self.params['period']:
            return []
        
        # 计算中轨（SMA）
        data['mb'] = data['close'].rolling(window=self.params['period']).mean()
        
        # 计算标准差
        data['std'] = data['close'].rolling(window=self.params['period']).std()
        
        # 计算上轨和下轨
        data['up'] = data['mb'] + self.params['std_dev_multiplier'] * data['std']
        data['dn'] = data['mb'] - self.params['std_dev_multiplier'] * data['std']
        
        signals = []
        
        # 获取最后两个数据点
        if len(data) >= 2:
            prev_close = data['close'].iloc[-2]
            curr_close = data['close'].iloc[-1]
            prev_dn = data['dn'].iloc[-2]
            curr_dn = data['dn'].iloc[-1]
            prev_up = data['up'].iloc[-2]
            curr_up = data['up'].iloc[-1]
            
            # 买入：价格下穿下轨后回升（或者直接跌破，这里简化为跌破下轨即买入，或者可以做反转逻辑）
            # 这里采用反转逻辑：前一根K线收盘价在下轨下方，当前K线收盘价回到下轨上方（更稳健）
            # 或者简单点：当前价格低于下轨
            
            # 简单逻辑：当前价格低于下轨 -> 买入
            if curr_close < curr_dn:
                 signals.append({
                    'action': 'buy',
                    'price': curr_close,
                    'volume': 100,
                    'reason': f'布林带策略：价格({curr_close:.2f})低于下轨({curr_dn:.2f})'
                })
            
            # 卖出：当前价格高于上轨 -> 卖出
            elif curr_close > curr_up:
                if self.positions.get('volume', 0) > 0:
                    signals.append({
                        'action': 'sell',
                        'price': curr_close,
                        'volume': self.positions['volume'],
                        'reason': f'布林带策略：价格({curr_close:.2f})高于上轨({curr_up:.2f})'
                    })
        
        return signals
    
    def get_params_schema(self) -> Dict[str, Any]:
        """参数schema"""
        return {
            'period': {
                'type': 'integer',
                'label': '均线周期',
                'default': 20,
                'min': 5,
                'max': 250
            },
            'std_dev_multiplier': {
                'type': 'float', # 注意这里是float
                'label': '标准差倍数',
                'default': 2,
                'min': 1,
                'max': 5
            }
        }
