"""
风险管理模块
提供止损、止盈、仓位管理等风险控制功能
"""
from typing import Dict, Any, Optional
from datetime import datetime
import pandas as pd


class RiskManager:
    """风险管理器"""
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        初始化风险管理器
        
        Args:
            config: 风险配置
        """
        config = config or {}
        
        # 止损止盈配置
        self.stop_loss_percent = config.get('stop_loss_percent', 0.05)  # 止损比例，默认5%
        self.take_profit_percent = config.get('take_profit_percent', 0.10)  # 止盈比例，默认10%
        self.trailing_stop_percent = config.get('trailing_stop_percent', 0.03)  # 移动止损比例，默认3%
        
        # 仓位管理配置
        self.max_position_percent = config.get('max_position_percent', 0.95)  # 最大仓位比例
        self.position_sizing_method = config.get('position_sizing_method', 'fixed')  # 仓位计算方法
        
        # 单笔交易风险配置
        self.max_single_loss_percent = config.get('max_single_loss_percent', 0.02)  # 单笔最大损失比例
        
        # 每日交易限制
        self.max_daily_trades = config.get('max_daily_trades', 10)  # 每日最大交易次数
        self.max_daily_loss_percent = config.get('max_daily_loss_percent', 0.05)  # 每日最大亏损比例
        
        # 跟踪状态
        self.highest_price = None  # 持仓后的最高价
        self.entry_price = None    # 入场价格
        self.daily_trades = {}     # 每日交易次数
        self.daily_pnl = {}        # 每日盈亏
    
    def check_entry_risk(self, capital: float, current_price: float, date: str = None) -> Dict[str, Any]:
        """
        检查入场风险
        
        Args:
            capital: 当前资金
            current_price: 当前价格
            date: 交易日期
            
        Returns:
            风险检查结果
        """
        result = {
            'allow_entry': True,
            'reason': '',
            'max_position': 0
        }
        
        # 检查每日交易次数
        if date:
            daily_count = self.daily_trades.get(date, 0)
            if daily_count >= self.max_daily_trades:
                result['allow_entry'] = False
                result['reason'] = f'已达到每日最大交易次数限制 ({self.max_daily_trades}次)'
                return result
        
        # 检查每日亏损
        if date:
            daily_loss = self.daily_pnl.get(date, 0)
            if daily_loss < -capital * self.max_daily_loss_percent:
                result['allow_entry'] = False
                result['reason'] = f'已达到每日最大亏损限制 ({self.max_daily_loss_percent:.1%})'
                return result
        
        # 计算建议仓位
        result['max_position'] = self.calculate_position_size(capital, current_price)
        
        return result
    
    def calculate_position_size(self, capital: float, price: float) -> int:
        """
        计算建议仓位
        
        Args:
            capital: 当前资金
            price: 当前价格
            
        Returns:
            建议购买数量
        """
        if self.position_sizing_method == 'fixed':
            # 固定仓位比例
            max_capital = capital * self.max_position_percent
            shares = int(max_capital / price / 100) * 100  # 按手（100股）购买
            return shares
        
        elif self.position_sizing_method == 'risk_based':
            # 基于风险的仓位（凯利公式简化版）
            risk_capital = capital * self.max_single_loss_percent
            risk_per_share = price * self.stop_loss_percent
            shares = int(risk_capital / risk_per_share / 100) * 100
            return min(shares, int(capital * self.max_position_percent / price / 100) * 100)
        
        return 0
    
    def check_exit_signal(self, current_price: float, entry_price: float = None) -> Dict[str, Any]:
        """
        检查出场信号
        
        Args:
            current_price: 当前价格
            entry_price: 入场价格（如果提供）
            
        Returns:
            出场信号
        """
        if entry_price:
            self.entry_price = entry_price
        
        if self.entry_price is None:
            return {'should_exit': False, 'reason': ''}
        
        # 更新最高价
        if self.highest_price is None or current_price > self.highest_price:
            self.highest_price = current_price
        
        # 计算收益率
        profit_percent = (current_price - self.entry_price) / self.entry_price
        
        # 检查止损
        if profit_percent <= -self.stop_loss_percent:
            return {
                'should_exit': True,
                'reason': f'触发止损 (亏损: {profit_percent:.2%})',
                'type': 'stop_loss'
            }
        
        # 检查止盈
        if profit_percent >= self.take_profit_percent:
            return {
                'should_exit': True,
                'reason': f'触发止盈 (盈利: {profit_percent:.2%})',
                'type': 'take_profit'
            }
        
        # 检查移动止损
        drawdown_from_high = (current_price - self.highest_price) / self.highest_price
        if drawdown_from_high <= -self.trailing_stop_percent:
            return {
                'should_exit': True,
                'reason': f'触发移动止损 (回撤: {drawdown_from_high:.2%})',
                'type': 'trailing_stop'
            }
        
        return {'should_exit': False, 'reason': ''}
    
    def update_trade_record(self, date: str, pnl: float):
        """
        更新交易记录
        
        Args:
            date: 交易日期
            pnl: 盈亏金额
        """
        # 更新交易次数
        self.daily_trades[date] = self.daily_trades.get(date, 0) + 1
        
        # 更新每日盈亏
        self.daily_pnl[date] = self.daily_pnl.get(date, 0) + pnl
    
    def reset_position(self):
        """重置持仓状态"""
        self.entry_price = None
        self.highest_price = None
    
    def get_risk_report(self) -> Dict[str, Any]:
        """
        获取风险报告
        
        Returns:
            风险统计报告
        """
        total_trades = sum(self.daily_trades.values())
        total_pnl = sum(self.daily_pnl.values())
        
        # 最大单日亏损
        max_daily_loss = min(self.daily_pnl.values()) if self.daily_pnl else 0
        
        # 最大单日盈利
        max_daily_profit = max(self.daily_pnl.values()) if self.daily_pnl else 0
        
        return {
            'total_trades': total_trades,
            'total_pnl': total_pnl,
            'trading_days': len(self.daily_trades),
            'max_daily_loss': max_daily_loss,
            'max_daily_profit': max_daily_profit,
            'config': {
                'stop_loss_percent': self.stop_loss_percent,
                'take_profit_percent': self.take_profit_percent,
                'trailing_stop_percent': self.trailing_stop_percent,
                'max_position_percent': self.max_position_percent
            }
        }
