from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from pydantic import BaseModel
import pandas as pd
import json
from datetime import datetime

from ..database import get_db
from ..models import BacktestResult, Strategy
from ..core.data_manager import DataManager
from ..core.backtest_engine import BacktestEngine
from ..strategies import STRATEGY_REGISTRY

router = APIRouter(prefix="/backtest", tags=["backtest"])


class BacktestRequest(BaseModel):
    strategy_id: int
    stock_code: str
    start_date: str
    end_date: str
    initial_capital: float = 100000


class BacktestResponse(BaseModel):
    id: int
    strategy_id: int
    stock_code: str
    start_date: str
    end_date: str
    initial_capital: float
    final_capital: float
    total_return: float
    annual_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    trades_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True


@router.post("/run")
def run_backtest(request: BacktestRequest, db: Session = Depends(get_db)):
    """执行回测"""
    # 获取策略
    strategy_model = db.query(Strategy).filter(Strategy.id == request.strategy_id).first()
    if not strategy_model:
        raise HTTPException(status_code=404, detail="策略不存在")
    
    # 检查策略类型
    if strategy_model.type not in STRATEGY_REGISTRY:
        raise HTTPException(status_code=400, detail="不支持的策略类型")
    
    # 获取K线数据
    data_manager = DataManager(db)
    kline_data = data_manager.get_kline_data(
        request.stock_code,
        request.start_date,
        request.end_date
    )
    
    if not kline_data:
        raise HTTPException(status_code=404, detail="没有找到K线数据，请先更新数据")
    
    # 转换为DataFrame
    df = pd.DataFrame([{
        'trade_date': k.trade_date,
        'open': k.open,
        'high': k.high,
        'low': k.low,
        'close': k.close,
        'volume': k.volume,
        'amount': k.amount
    } for k in kline_data])
    
    # 创建策略实例
    params = json.loads(strategy_model.params) if strategy_model.params else {}
    strategy_class = STRATEGY_REGISTRY[strategy_model.type]
    strategy = strategy_class(params)
    
    # 运行回测
    engine = BacktestEngine(strategy, initial_capital=request.initial_capital)
    result = engine.run(df)
    
    # 保存结果
    backtest_result = BacktestResult(
        strategy_id=request.strategy_id,
        stock_code=request.stock_code,
        start_date=request.start_date,
        end_date=request.end_date,
        initial_capital=result['initial_capital'],
        final_capital=result['final_capital'],
        total_return=result['total_return'],
        annual_return=result['annual_return'],
        sharpe_ratio=result['sharpe_ratio'],
        max_drawdown=result['max_drawdown'],
        win_rate=result['win_rate'],
        trades_count=result['trades_count'],
        result_data=json.dumps(result, ensure_ascii=False, default=str)
    )
    db.add(backtest_result)
    db.commit()
    db.refresh(backtest_result)
    
    return {
        'id': backtest_result.id,
        'strategy_id': backtest_result.strategy_id,
        'stock_code': backtest_result.stock_code,
        'start_date': backtest_result.start_date,
        'end_date': backtest_result.end_date,
        'initial_capital': backtest_result.initial_capital,
        'final_capital': backtest_result.final_capital,
        'total_return': backtest_result.total_return,
        'annual_return': backtest_result.annual_return,
        'sharpe_ratio': backtest_result.sharpe_ratio,
        'max_drawdown': backtest_result.max_drawdown,
        'win_rate': backtest_result.win_rate,
        'trades_count': backtest_result.trades_count,
        'created_at': backtest_result.created_at,
        'result_detail': result
    }


@router.get("/results", response_model=List[BacktestResponse])
def get_backtest_results(
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取回测结果列表"""
    results = db.query(BacktestResult).order_by(
        BacktestResult.created_at.desc()
    ).offset(skip).limit(limit).all()
    return results


@router.get("/results/{result_id}")
def get_backtest_result(result_id: int, db: Session = Depends(get_db)):
    """获取回测结果详情"""
    result = db.query(BacktestResult).filter(BacktestResult.id == result_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="回测结果不存在")
    
    result_data = json.loads(result.result_data) if result.result_data else {}
    
    return {
        'id': result.id,
        'strategy_id': result.strategy_id,
        'stock_code': result.stock_code,
        'start_date': result.start_date,
        'end_date': result.end_date,
        'initial_capital': result.initial_capital,
        'final_capital': result.final_capital,
        'total_return': result.total_return,
        'annual_return': result.annual_return,
        'sharpe_ratio': result.sharpe_ratio,
        'max_drawdown': result.max_drawdown,
        'win_rate': result.win_rate,
        'trades_count': result.trades_count,
        'created_at': result.created_at,
        'result_detail': result_data
    }
