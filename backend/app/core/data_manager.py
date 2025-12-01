from typing import List, Optional
from sqlalchemy.orm import Session
from ..models import Stock, DailyKLine
from ..datasources import AKShareAPI, TushareAPI


class DataManager:
    """数据管理器 - 统一管理多数据源"""
    
    def __init__(self, db: Session):
        self.db = db
        self.sources = [
            AKShareAPI(),
            TushareAPI(),
        ]
    
    def get_available_source(self):
        """获取可用的数据源"""
        for source in self.sources:
            if source.is_available():
                return source
        return None
    
    def update_stock_list(self) -> int:
        """更新股票列表"""
        source = self.get_available_source()
        if not source:
            print("没有可用的数据源")
            return 0
        
        print(f"使用数据源: {source.name}")
        stocks_data = source.get_stock_list()
        
        count = 0
        for stock_data in stocks_data:
            # 检查是否已存在
            existing = self.db.query(Stock).filter(
                Stock.ts_code == stock_data['ts_code']
            ).first()
            
            if existing:
                # 更新
                for key, value in stock_data.items():
                    setattr(existing, key, value)
            else:
                # 新增
                stock = Stock(**stock_data)
                self.db.add(stock)
            count += 1
        
        self.db.commit()
        print(f"更新了 {count} 只股票")
        return count
    
    def update_kline_data(self, ts_code: str, start_date: str, end_date: str) -> int:
        """更新K线数据"""
        source = self.get_available_source()
        if not source:
            print("没有可用的数据源")
            return 0
        
        kline_data = source.get_daily_kline(ts_code, start_date, end_date)
        
        count = 0
        for data in kline_data:
            # 检查是否已存在
            existing = self.db.query(DailyKLine).filter(
                DailyKLine.ts_code == data['ts_code'],
                DailyKLine.trade_date == data['trade_date']
            ).first()
            
            if not existing:
                kline = DailyKLine(**data)
                self.db.add(kline)
                count += 1
        
        self.db.commit()
        print(f"更新了 {count} 条K线数据")
        return count
    
    def get_kline_data(self, ts_code: str, start_date: str, end_date: str) -> List[DailyKLine]:
        """获取K线数据"""
        return self.db.query(DailyKLine).filter(
            DailyKLine.ts_code == ts_code,
            DailyKLine.trade_date >= start_date,
            DailyKLine.trade_date <= end_date
        ).order_by(DailyKLine.trade_date).all()
    
    def get_stock_list(self, market: Optional[str] = None) -> List[Stock]:
        """获取股票列表"""
        query = self.db.query(Stock)
        if market:
            query = query.filter(Stock.market == market)
        return query.all()
