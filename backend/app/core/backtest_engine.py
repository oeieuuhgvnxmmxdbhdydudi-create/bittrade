from typing import Dict, Any, List
from datetime import datetime
import pandas as pd
import numpy as np
from ..core.strategy_base import StrategyBase
from ..config import DEFAULT_COMMISSION, DEFAULT_SLIPPAGE


class BacktestEngine:
    """回测引擎"""
    
    def __init__(
        self,
        strategy: StrategyBase,
        initial_capital: float = 100000,
        commission: float = DEFAULT_COMMISSION,
        slippage: float = DEFAULT_SLIPPAGE
    ):
        """
        初始化回测引擎
        
        Args:
            strategy: 策略实例
            initial_capital: 初始资金
            commission: 手续费率
            slippage: 滑点率
        """
        self.strategy = strategy
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        
        # 回测状态
        self.cash = initial_capital
        self.position = 0  # 持仓数量
        self.position_cost = 0  # 持仓成本
        
        # 记录
        self.trades = []  # 交易记录
        self.daily_values = []  # 每日资产
        self.daily_returns = []  # 每日收益率
    
    def run(self, data: pd.DataFrame) -> Dict[str, Any]:
        """
        运行回测
        
        Args:
            data: K线数据DataFrame
        
        Returns:
            回测结果字典
        """
        # 初始化策略
        self.strategy.initialize(self.initial_capital)
        
        # 重置状态
        self.cash = self.initial_capital
        self.position = 0
        self.position_cost = 0
        self.trades = []
        self.daily_values = []
        self.daily_returns = []
        
        # 确保数据按日期排序
        data = data.sort_values('trade_date').reset_index(drop=True)
        
        # 逐日回测
        for i in range(len(data)):
            current_data = data.iloc[:i+1].copy()
            current_price = data.iloc[i]['close']
            current_date = data.iloc[i]['trade_date']
            
            # 获取策略信号
            signals = self.strategy.on_data(current_data)
            
            # 执行交易
            for signal in signals:
                self._execute_trade(signal, current_date)
            
            # 记录每日资产
            total_value = self.cash + self.position * current_price
            self.daily_values.append({
                'date': current_date,
                'cash': self.cash,
                'position_value': self.position * current_price,
                'total_value': total_value,
                'position': self.position
            })
            
            # 计算每日收益率
            if i > 0:
                prev_value = self.daily_values[i-1]['total_value']
                daily_return = (total_value - prev_value) / prev_value
                self.daily_returns.append(daily_return)
        
        # 计算绩效指标
        return self._calculate_performance(data)
    
    def _execute_trade(self, signal: Dict[str, Any], date: str):
        """执行交易"""
        action = signal['action']
        price = signal['price']
        volume = signal['volume']
        
        # 考虑滑点
        if action == 'buy':
            actual_price = price * (1 + self.slippage)
            cost = actual_price * volume
            commission_fee = cost * self.commission
            total_cost = cost + commission_fee
            
            # 检查资金是否足够
            if total_cost <= self.cash:
                self.cash -= total_cost
                self.position += volume
                self.position_cost += cost
                
                self.trades.append({
                    'date': date,
                    'action': 'buy',
                    'price': actual_price,
                    'volume': volume,
                    'cost': total_cost,
                    'reason': signal.get('reason', '')
                })
        
        elif action == 'sell':
            actual_price = price * (1 - self.slippage)
            
            # 检查持仓是否足够
            if volume <= self.position:
                revenue = actual_price * volume
                commission_fee = revenue * self.commission
                net_revenue = revenue - commission_fee
                
                self.cash += net_revenue
                self.position -= volume
                
                # 计算盈亏
                avg_cost = self.position_cost / (self.position + volume) if (self.position + volume) > 0 else 0
                profit = (actual_price - avg_cost) * volume - commission_fee
                
                self.trades.append({
                    'date': date,
                    'action': 'sell',
                    'price': actual_price,
                    'volume': volume,
                    'revenue': net_revenue,
                    'profit': profit,
                    'reason': signal.get('reason', '')
                })
                
                # 更新持仓成本
                if self.position > 0:
                    self.position_cost = avg_cost * self.position
                else:
                    self.position_cost = 0
    
    def _calculate_performance(self, data: pd.DataFrame) -> Dict[str, Any]:
        """计算绩效指标"""
        if not self.daily_values:
            return {}
        
        # 最终资产
        final_value = self.daily_values[-1]['total_value']
        
        # 总收益率
        total_return = (final_value - self.initial_capital) / self.initial_capital
        
        # 年化收益率
        days = len(self.daily_values)
        annual_return = (1 + total_return) ** (252 / days) - 1 if days > 0 else 0
        
        # 最大回撤
        max_drawdown = self._calculate_max_drawdown()
        
        # 夏普比率
        sharpe_ratio = self._calculate_sharpe_ratio()
        
        # 胜率
        win_rate = self._calculate_win_rate()
        
        return {
            'initial_capital': self.initial_capital,
            'final_capital': final_value,
            'total_return': total_return,
            'annual_return': annual_return,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'win_rate': win_rate,
            'trades_count': len(self.trades),
            'trades': self.trades,
            'daily_values': self.daily_values,
            'daily_returns': self.daily_returns
        }
    
    def _calculate_max_drawdown(self) -> float:
        """计算最大回撤"""
        if not self.daily_values:
            return 0
        
        values = [d['total_value'] for d in self.daily_values]
        max_drawdown = 0
        peak = values[0]
        
        for value in values:
            if value > peak:
                peak = value
            drawdown = (peak - value) / peak
            if drawdown > max_drawdown:
                max_drawdown = drawdown
        
        return max_drawdown
    
    def _calculate_sharpe_ratio(self) -> float:
        """计算夏普比率"""
        if not self.daily_returns:
            return 0
        
        returns = np.array(self.daily_returns)
        if len(returns) == 0:
            return 0
        
        mean_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0
        
        # 年化夏普比率（假设无风险利率为0）
        sharpe = (mean_return / std_return) * np.sqrt(252)
        return sharpe
    
    def _calculate_win_rate(self) -> float:
        """计算胜率"""
        if not self.trades:
            return 0
        
        sell_trades = [t for t in self.trades if t['action'] == 'sell']
        if not sell_trades:
            return 0
        
        win_count = sum(1 for t in sell_trades if t.get('profit', 0) > 0)
        return win_count / len(sell_trades)
