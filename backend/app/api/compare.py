"""
多策略对比API
支持同时运行多个策略并对比结果
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from pydantic import BaseModel
import pandas as pd
import json
from concurrent.futures import ThreadPoolExecutor, as_completed

from ..database import get_db
from ..models import Strategy
from ..core.data_manager import DataManager
from ..core.backtest_engine import BacktestEngine
from ..strategies import STRATEGY_REGISTRY
from ..utils.logger import logger, log_backtest_start, log_backtest_complete
from ..utils.response import success_response, error_response
import time

router = APIRouter(prefix="/compare", tags=["compare"])


class CompareRequest(BaseModel):
    """多策略对比请求"""
    strategy_ids: List[int]  # 策略ID列表
    stock_code: str
    start_date: str
    end_date: str
    initial_capital: float = 100000


class CompareResponse(BaseModel):
    """对比结果"""
    stock_code: str
    start_date: str
    end_date: str
    strategies: List[Dict[str, Any]]
    ranking: List[Dict[str, Any]]
    summary: Dict[str, Any]


@router.post("/strategies")
def compare_strategies(request: CompareRequest, db: Session = Depends(get_db)):
    """
    多策略对比
    同时运行多个策略并对比绩效
    """
    try:
        if len(request.strategy_ids) < 2:
            return error_response("至少需要选择2个策略进行对比", 400)
        
        if len(request.strategy_ids) > 10:
            return error_response("最多只能对比10个策略", 400)
        
        # 获取所有策略
        strategies = []
        for strategy_id in request.strategy_ids:
            strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
            if not strategy:
                return error_response(f"策略ID {strategy_id} 不存在", 404)
            if strategy.type not in STRATEGY_REGISTRY:
                return error_response(f"不支持的策略类型: {strategy.type}", 400)
            strategies.append(strategy)
        
        # 获取K线数据
        data_manager = DataManager(db)
        kline_data = data_manager.get_kline_data(
            request.stock_code,
            request.start_date,
            request.end_date
        )
        
        if not kline_data:
            return error_response("没有找到K线数据，请先更新数据", 404)
        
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
        
        # 并行运行所有策略回测
        results = []
        
        def run_single_backtest(strategy_model):
            """运行单个策略回测"""
            try:
                start_time = time.time()
                log_backtest_start(request.stock_code, strategy_model.name)
                
                # 创建策略实例
                params = json.loads(strategy_model.params) if strategy_model.params else {}
                strategy_class = STRATEGY_REGISTRY[strategy_model.type]
                strategy = strategy_class(params)
                
                # 运行回测
                engine = BacktestEngine(strategy, initial_capital=request.initial_capital)
                result = engine.run(df)
                
                duration = time.time() - start_time
                log_backtest_complete(
                    request.stock_code,
                    strategy_model.name,
                    duration,
                    result['total_return']
                )
                
                return {
                    'strategy_id': strategy_model.id,
                    'strategy_name': strategy_model.name,
                    'strategy_type': strategy_model.type,
                    'result': result,
                    'duration': duration
                }
            except Exception as e:
                logger.error(f"策略 {strategy_model.name} 回测失败: {e}")
                return {
                    'strategy_id': strategy_model.id,
                    'strategy_name': strategy_model.name,
                    'error': str(e)
                }
        
        # 使用线程池并行执行
        with ThreadPoolExecutor(max_workers=min(len(strategies), 5)) as executor:
            futures = {executor.submit(run_single_backtest, s): s for s in strategies}
            for future in as_completed(futures):
                results.append(future.result())
        
        # 过滤出成功的结果
        successful_results = [r for r in results if 'error' not in r]
        failed_results = [r for r in results if 'error' in r]
        
        if not successful_results:
            return error_response("所有策略回测均失败", 500)
        
        # 计算排名
        ranking = sorted(
            successful_results,
            key=lambda x: x['result']['total_return'],
            reverse=True
        )
        
        # 生成排名列表
        ranking_list = []
        for idx, item in enumerate(ranking, 1):
            ranking_list.append({
                'rank': idx,
                'strategy_id': item['strategy_id'],
                'strategy_name': item['strategy_name'],
                'total_return': item['result']['total_return'],
                'sharpe_ratio': item['result']['sharpe_ratio'],
                'max_drawdown': item['result']['max_drawdown'],
                'win_rate': item['result']['win_rate']
            })
        
        # 生成汇总信息
        summary = {
            'total_strategies': len(request.strategy_ids),
            'successful': len(successful_results),
            'failed': len(failed_results),
            'best_strategy': ranking_list[0] if ranking_list else None,
            'worst_strategy': ranking_list[-1] if ranking_list else None,
            'avg_return': sum(r['result']['total_return'] for r in successful_results) / len(successful_results),
            'avg_sharpe': sum(r['result']['sharpe_ratio'] for r in successful_results) / len(successful_results)
        }
        
        # 准备返回数据
        response_data = {
            'stock_code': request.stock_code,
            'start_date': request.start_date,
            'end_date': request.end_date,
            'strategies': successful_results,
            'ranking': ranking_list,
            'summary': summary,
            'failed': failed_results
        }
        
        return success_response(response_data, "多策略对比完成")
        
    except Exception as e:
        logger.error(f"多策略对比失败: {e}")
        return error_response(f"多策略对比失败: {str(e)}", 500)


@router.get("/metrics")
def get_comparison_metrics():
    """
    获取对比指标说明
    """
    metrics = {
        'total_return': {
            'name': '总收益率',
            'description': '策略期间的总收益率',
            'unit': '%',
            'better': 'higher'
        },
        'annual_return': {
            'name': '年化收益率',
            'description': '年化后的收益率',
            'unit': '%',
            'better': 'higher'
        },
        'sharpe_ratio': {
            'name': '夏普比率',
            'description': '风险调整后收益，值越大越好',
            'unit': '',
            'better': 'higher'
        },
        'max_drawdown': {
            'name': '最大回撤',
            'description': '从高点到低点的最大跌幅',
            'unit': '%',
            'better': 'lower'
        },
        'win_rate': {
            'name': '胜率',
            'description': '盈利交易占总交易的比例',
            'unit': '%',
            'better': 'higher'
        },
        'trades_count': {
            'name': '交易次数',
            'description': '总交易次数',
            'unit': '次',
            'better': 'neutral'
        }
    }
    
    return success_response(metrics, "获取对比指标说明成功")
