from abc import ABC, abstractmethod
from typing import Optional


class DataSourceBase(ABC):
    """数据源基类"""
    
    @abstractmethod
    def get_stock_list(self):
        """获取股票列表"""
        pass
    
    @abstractmethod
    def get_daily_kline(self, ts_code: str, start_date: str, end_date: str):
        """获取日线数据"""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """检查数据源是否可用"""
        pass
