import tushare as ts
import pandas as pd
from .base import DataSourceBase
from ..config import TUSHARE_TOKEN


class TushareAPI(DataSourceBase):
    """Tushare数据源"""
    
    def __init__(self):
        self.name = "Tushare"
        self.pro = None
        if TUSHARE_TOKEN:
            ts.set_token(TUSHARE_TOKEN)
            self.pro = ts.pro_api()
    
    def get_stock_list(self):
        """获取A股股票列表"""
        if not self.pro:
            print("Tushare未配置token")
            return []
        
        try:
            df = self.pro.stock_basic(
                exchange='',
                list_status='L',
                fields='ts_code,symbol,name,area,industry,market,list_date'
            )
            
            result = []
            for _, row in df.iterrows():
                result.append({
                    'ts_code': row['ts_code'],
                    'symbol': row['symbol'],
                    'name': row['name'],
                    'area': row['area'] if pd.notna(row['area']) else '',
                    'industry': row['industry'] if pd.notna(row['industry']) else '',
                    'market': row['market'] if pd.notna(row['market']) else '',
                    'list_date': row['list_date'] if pd.notna(row['list_date']) else ''
                })
            return result
        except Exception as e:
            print(f"Tushare获取股票列表失败: {e}")
            return []
    
    def get_daily_kline(self, ts_code: str, start_date: str, end_date: str):
        """获取日线数据"""
        if not self.pro:
            print("Tushare未配置token")
            return []
        
        try:
            df = self.pro.daily(
                ts_code=ts_code,
                start_date=start_date.replace('-', ''),
                end_date=end_date.replace('-', '')
            )
            
            result = []
            for _, row in df.iterrows():
                result.append({
                    'ts_code': row['ts_code'],
                    'trade_date': row['trade_date'],
                    'open': float(row['open']),
                    'high': float(row['high']),
                    'low': float(row['low']),
                    'close': float(row['close']),
                    'volume': float(row['vol']) * 100,  # Tushare单位是手，转换为股
                    'amount': float(row['amount']) * 1000  # Tushare单位是千元，转换为元
                })
            return result
        except Exception as e:
            print(f"Tushare获取K线数据失败 {ts_code}: {e}")
            return []
    
    def is_available(self) -> bool:
        """检查数据源是否可用"""
        return self.pro is not None
