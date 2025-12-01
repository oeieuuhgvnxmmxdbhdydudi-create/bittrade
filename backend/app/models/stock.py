from sqlalchemy import Column, Integer, String, Float, Text, DateTime, UniqueConstraint
from datetime import datetime
from ..database import Base


class Stock(Base):
    """股票基本信息表"""
    __tablename__ = "stocks"

    ts_code = Column(String(20), primary_key=True)  # 股票代码
    symbol = Column(String(10))                      # 简称代码
    name = Column(String(50))                        # 股票名称
    area = Column(String(20))                        # 地域
    industry = Column(String(50))                    # 行业
    market = Column(String(20))                      # 市场类型
    list_date = Column(String(10))                   # 上市日期


class DailyKLine(Base):
    """日线数据表"""
    __tablename__ = "daily_kline"
    __table_args__ = (
        UniqueConstraint('ts_code', 'trade_date', name='uix_code_date'),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    ts_code = Column(String(20), index=True)         # 股票代码
    trade_date = Column(String(10), index=True)      # 交易日期
    open = Column(Float)                             # 开盘价
    high = Column(Float)                             # 最高价
    low = Column(Float)                              # 最低价
    close = Column(Float)                            # 收盘价
    volume = Column(Float)                           # 成交量
    amount = Column(Float)                           # 成交额
