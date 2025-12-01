from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models import Stock
from ..core.data_manager import DataManager
from pydantic import BaseModel

router = APIRouter(prefix="/data", tags=["data"])


class StockResponse(BaseModel):
    ts_code: str
    symbol: str
    name: str
    area: str
    industry: str
    market: str
    list_date: str
    
    class Config:
        from_attributes = True


class KLineResponse(BaseModel):
    ts_code: str
    trade_date: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    amount: float
    
    class Config:
        from_attributes = True


class UpdateStockRequest(BaseModel):
    pass


class UpdateKLineRequest(BaseModel):
    ts_code: str
    start_date: str
    end_date: str


class StockListResponse(BaseModel):
    total: int
    items: List[StockResponse]

@router.get("/stocks", response_model=StockListResponse)
def get_stocks(
    market: str = None,
    skip: int = 0,
    limit: int = 20,
    search: str = None,
    db: Session = Depends(get_db)
):
    """获取股票列表（分页）"""
    query = db.query(Stock)
    
    if market:
        query = query.filter(Stock.market == market)
        
    if search:
        search = f"%{search}%"
        query = query.filter(
            (Stock.ts_code.like(search)) | 
            (Stock.name.like(search))
        )
        
    total = query.count()
    stocks = query.offset(skip).limit(limit).all()
    
    return {
        "total": total,
        "items": stocks
    }


@router.get("/stocks/{ts_code}", response_model=StockResponse)
def get_stock(ts_code: str, db: Session = Depends(get_db)):
    """获取股票详情"""
    stock = db.query(Stock).filter(Stock.ts_code == ts_code).first()
    if not stock:
        raise HTTPException(status_code=404, detail="股票不存在")
    return stock


@router.get("/kline/{ts_code}", response_model=List[KLineResponse])
def get_kline(
    ts_code: str,
    start_date: str,
    end_date: str,
    db: Session = Depends(get_db)
):
    """获取K线数据"""
    data_manager = DataManager(db)
    kline_data = data_manager.get_kline_data(ts_code, start_date, end_date)
    return kline_data


@router.post("/update/stocks")
def update_stocks(db: Session = Depends(get_db)):
    """更新股票列表"""
    data_manager = DataManager(db)
    count = data_manager.update_stock_list()
    return {"message": f"成功更新 {count} 只股票"}


@router.post("/update/kline")
def update_kline(request: UpdateKLineRequest, db: Session = Depends(get_db)):
    """更新K线数据"""
    data_manager = DataManager(db)
    count = data_manager.update_kline_data(
        request.ts_code,
        request.start_date,
        request.end_date
    )
    return {"message": f"成功更新 {count} 条K线数据"}
