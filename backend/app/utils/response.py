"""
统一API响应格式
提供标准化的成功和错误响应
"""
from typing import Any, Optional, Dict
from pydantic import BaseModel


class APIResponse(BaseModel):
    """标准API响应格式"""
    success: bool
    data: Optional[Any] = None
    message: str = ""
    code: int = 200
    
    class Config:
        json_encoders = {
            # 可以在这里添加自定义类型的序列化方式
        }


def success_response(
    data: Any = None, 
    message: str = "操作成功",
    code: int = 200
) -> Dict:
    """
    成功响应
    
    Args:
        data: 响应数据
        message: 提示信息
        code: 状态码
        
    Returns:
        标准化的成功响应
    """
    return {
        "success": True,
        "data": data,
        "message": message,
        "code": code
    }


def error_response(
    message: str = "操作失败",
    code: int = 400,
    data: Any = None
) -> Dict:
    """
    错误响应
    
    Args:
        message: 错误信息
        code: 错误码
        data: 附加数据
        
    Returns:
        标准化的错误响应
    """
    return {
        "success": False,
        "data": data,
        "message": message,
        "code": code
    }


def paginated_response(
    items: list,
    total: int,
    page: int = 1,
    page_size: int = 20,
    message: str = "查询成功"
) -> Dict:
    """
    分页响应
    
    Args:
        items: 数据列表
        total: 总数
        page: 当前页码
        page_size: 每页大小
        message: 提示信息
        
    Returns:
        标准化的分页响应
    """
    return success_response(
        data={
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": (total + page_size - 1) // page_size
        },
        message=message
    )


# 常用错误响应预定义
class ErrorMessages:
    """常用错误消息"""
    NOT_FOUND = "资源不存在"
    INVALID_PARAMS = "参数错误"
    UNAUTHORIZED = "未授权"
    FORBIDDEN = "禁止访问"
    SERVER_ERROR = "服务器内部错误"
    DATABASE_ERROR = "数据库操作失败"
    EXTERNAL_API_ERROR = "外部API调用失败"
    DATA_NOT_FOUND = "未找到数据，请先更新数据"
    STRATEGY_NOT_FOUND = "策略不存在"
    BACKTEST_FAILED = "回测执行失败"
