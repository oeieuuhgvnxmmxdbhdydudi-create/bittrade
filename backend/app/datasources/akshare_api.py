import akshare as ak
import pandas as pd
from .base import DataSourceBase
import logging

logger = logging.getLogger(__name__)


class AKShareAPI(DataSourceBase):
    """AKShare数据源"""
    
    def __init__(self):
        self.name = "AKShare"
        self._available = None  # 缓存可用性状态
    
    def get_stock_list(self):
        """获取A股股票列表"""
        try:
            logger.info("正在从AKShare获取股票列表...")
            # 获取沪深A股列表
            df = ak.stock_info_a_code_name()
            
            # 转换为统一格式
            result = []
            for _, row in df.iterrows():
                result.append({
                    'ts_code': row['code'],
                    'symbol': row['code'],
                    'name': row['name'],
                    'area': '',
                    'industry': '',
                    'market': 'A股',
                    'list_date': ''
                })
            logger.info(f"成功获取 {len(result)} 只股票")
            return result
        except Exception as e:
            logger.error(f"AKShare获取股票列表失败: {e}")
            return []
    
    def get_daily_kline(self, ts_code: str, start_date: str, end_date: str):
        """获取日线数据"""
        try:
            # AKShare使用6位代码
            symbol = ts_code.split('.')[0] if '.' in ts_code else ts_code
            
            logger.info(f"正在获取 {symbol} 的K线数据: {start_date} ~ {end_date}")
            
            # 获取历史数据
            df = ak.stock_zh_a_hist(
                symbol=symbol,
                period="daily",
                start_date=start_date.replace('-', ''),
                end_date=end_date.replace('-', ''),
                adjust="qfq"  # 前复权
            )
            
            if df.empty:
                logger.warning(f"AKShare返回空数据: {symbol} ({start_date} ~ {end_date})")
                return []
            
            # 转换为统一格式
            result = []
            for _, row in df.iterrows():
                result.append({
                    'ts_code': ts_code,
                    'trade_date': row['日期'],
                    'open': float(row['开盘']),
                    'high': float(row['最高']),
                    'low': float(row['最低']),
                    'close': float(row['收盘']),
                    'volume': float(row['成交量']),
                    'amount': float(row['成交额'])
                })
            logger.info(f"成功获取 {len(result)} 条K线数据")
            return result
        except Exception as e:
            logger.error(f"AKShare获取K线数据失败 {ts_code}: {e}")
            return []
    
    def is_available(self) -> bool:
        """检查数据源是否可用"""
        if self._available is not None:
            return self._available
            
        try:
            logger.info("检测AKShare数据源可用性...")
            # 简单的导入测试，不实际请求网络
            import akshare
            self._available = True
            logger.info("AKShare数据源可用")
            return True
        except Exception as e:
            logger.error(f"AKShare数据源不可用: {e}")
            self._available = False
            return False
