from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from datetime import datetime
from ..database import Base


class BacktestResult(Base):
    """回测结果表"""
    __tablename__ = "backtest_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    strategy_id = Column(Integer, ForeignKey('strategies.id'))
    stock_code = Column(String(20))                   # 股票代码
    start_date = Column(String(10))                   # 开始日期
    end_date = Column(String(10))                     # 结束日期
    initial_capital = Column(Float)                   # 初始资金
    final_capital = Column(Float)                     # 最终资金
    total_return = Column(Float)                      # 总收益率
    annual_return = Column(Float)                     # 年化收益率
    sharpe_ratio = Column(Float)                      # 夏普比率
    max_drawdown = Column(Float)                      # 最大回撤
    win_rate = Column(Float)                          # 胜率
    trades_count = Column(Integer)                    # 交易次数
    result_data = Column(Text)                        # 详细结果（JSON）
    created_at = Column(DateTime, default=datetime.now)
