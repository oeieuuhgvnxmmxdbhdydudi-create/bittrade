from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from pydantic import BaseModel
from ..database import get_db
from ..models import Strategy
from ..strategies import STRATEGY_REGISTRY
import json
from datetime import datetime

router = APIRouter(prefix="/strategies", tags=["strategies"])


class StrategyCreate(BaseModel):
    name: str
    type: str
    params: Dict[str, Any]
    description: str = ""


class StrategyUpdate(BaseModel):
    name: str = None
    params: Dict[str, Any] = None
    description: str = None


class StrategyResponse(BaseModel):
    id: int
    name: str
    type: str
    params: Dict[str, Any]
    description: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[StrategyResponse])
def get_strategies(db: Session = Depends(get_db)):
    """获取策略列表"""
    strategies = db.query(Strategy).all()
    result = []
    for s in strategies:
        result.append({
            'id': s.id,
            'name': s.name,
            'type': s.type,
            'params': json.loads(s.params) if s.params else {},
            'description': s.description or '',
            'created_at': s.created_at,
            'updated_at': s.updated_at
        })
    return result


@router.get("/types")
def get_strategy_types():
    """获取可用的策略类型"""
    types = []
    for key, strategy_class in STRATEGY_REGISTRY.items():
        instance = strategy_class()
        types.append({
            'type': key,
            'name': strategy_class.__name__,
            'params_schema': instance.get_params_schema()
        })
    return types


@router.get("/{strategy_id}", response_model=StrategyResponse)
def get_strategy(strategy_id: int, db: Session = Depends(get_db)):
    """获取策略详情"""
    strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not strategy:
        raise HTTPException(status_code=404, detail="策略不存在")
    
    return {
        'id': strategy.id,
        'name': strategy.name,
        'type': strategy.type,
        'params': json.loads(strategy.params) if strategy.params else {},
        'description': strategy.description or '',
        'created_at': strategy.created_at,
        'updated_at': strategy.updated_at
    }


@router.post("", response_model=StrategyResponse)
def create_strategy(request: StrategyCreate, db: Session = Depends(get_db)):
    """创建策略"""
    # 检查策略类型是否存在
    if request.type not in STRATEGY_REGISTRY:
        raise HTTPException(status_code=400, detail="不支持的策略类型")
    
    # 检查名称是否重复
    existing = db.query(Strategy).filter(Strategy.name == request.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="策略名称已存在")
    
    strategy = Strategy(
        name=request.name,
        type=request.type,
        params=json.dumps(request.params),
        description=request.description
    )
    db.add(strategy)
    db.commit()
    db.refresh(strategy)
    
    return {
        'id': strategy.id,
        'name': strategy.name,
        'type': strategy.type,
        'params': json.loads(strategy.params),
        'description': strategy.description,
        'created_at': strategy.created_at,
        'updated_at': strategy.updated_at
    }


@router.put("/{strategy_id}", response_model=StrategyResponse)
def update_strategy(
    strategy_id: int,
    request: StrategyUpdate,
    db: Session = Depends(get_db)
):
    """更新策略"""
    strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not strategy:
        raise HTTPException(status_code=404, detail="策略不存在")
    
    if request.name:
        strategy.name = request.name
    if request.params:
        strategy.params = json.dumps(request.params)
    if request.description is not None:
        strategy.description = request.description
    
    strategy.updated_at = datetime.now()
    db.commit()
    db.refresh(strategy)
    
    return {
        'id': strategy.id,
        'name': strategy.name,
        'type': strategy.type,
        'params': json.loads(strategy.params),
        'description': strategy.description,
        'created_at': strategy.created_at,
        'updated_at': strategy.updated_at
    }


@router.delete("/{strategy_id}")
def delete_strategy(strategy_id: int, db: Session = Depends(get_db)):
    """删除策略"""
    strategy = db.query(Strategy).filter(Strategy.id == strategy_id).first()
    if not strategy:
        raise HTTPException(status_code=404, detail="策略不存在")
    
    db.delete(strategy)
    db.commit()
    return {"message": "策略已删除"}
