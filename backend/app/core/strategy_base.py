from abc import ABC, abstractmethod
from typing import Dict, Any, List
import pandas as pd


class StrategyBase(ABC):
    """策略基类"""
    
    def __init__(self, params: Dict[str, Any] = None):
        """
        初始化策略
        
        Args:
            params: 策略参数字典
        """
        self.params = params or {}
        self.name = self.__class__.__name__
        self.positions = {}  # 持仓信息
        self.cash = 0        # 可用资金
        self.total_value = 0 # 总资产
    
    @abstractmethod
    def on_data(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        处理数据，生成交易信号
        
        Args:
            data: K线数据DataFrame，包含 open, high, low, close, volume等列
        
        Returns:
            交易信号列表，每个信号是一个字典：
            {
                'action': 'buy' or 'sell',
                'price': 价格,
                'volume': 数量,
                'reason': 原因
            }
        """
        pass
    
    @abstractmethod
    def get_params_schema(self) -> Dict[str, Any]:
        """
        获取策略参数的schema定义
        
        Returns:
            参数schema字典，用于前端展示和验证
        """
        pass
    
    def initialize(self, initial_cash: float):
        """初始化策略状态"""
        self.cash = initial_cash
        self.total_value = initial_cash
        self.positions = {}
    
    def update_position(self, action: str, price: float, volume: int):
        """更新持仓"""
        if action == 'buy':
            cost = price * volume
            if cost <= self.cash:
                self.cash -= cost
                self.positions['volume'] = self.positions.get('volume', 0) + volume
                self.positions['cost'] = self.positions.get('cost', 0) + cost
        elif action == 'sell':
            if self.positions.get('volume', 0) >= volume:
                self.cash += price * volume
                self.positions['volume'] -= volume
                if self.positions['volume'] == 0:
                    self.positions = {}
    
    def get_position_value(self, current_price: float) -> float:
        """获取持仓市值"""
        return self.positions.get('volume', 0) * current_price
    
    def get_total_value(self, current_price: float) -> float:
        """获取总资产"""
        return self.cash + self.get_position_value(current_price)
