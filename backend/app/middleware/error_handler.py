"""
全局错误处理中间件
捕获并统一处理所有异常
"""
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import traceback
import time

from ..utils.logger import logger, log_error
from ..utils.response import error_response, ErrorMessages


async def error_handler_middleware(request: Request, call_next):
    """
    全局错误处理中间件
    捕获所有异常并返回统一格式的错误响应
    """
    start_time = time.time()
    
    try:
        response = await call_next(request)
        
        # 记录请求耗时
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        
        return response
        
    except StarletteHTTPException as exc:
        # HTTP异常
        logger.warning(f"HTTP异常: {exc.status_code} - {exc.detail}")
        return JSONResponse(
            status_code=exc.status_code,
            content=error_response(
                message=exc.detail,
                code=exc.status_code
            )
        )
        
    except RequestValidationError as exc:
        # 参数验证错误
        errors = []
        for error in exc.errors():
            field = " -> ".join(str(loc) for loc in error["loc"])
            errors.append(f"{field}: {error['msg']}")
        
        error_msg = "参数验证失败: " + "; ".join(errors)
        logger.warning(f"参数验证错误: {error_msg}")
        
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=error_response(
                message=error_msg,
                code=422,
                data={"errors": exc.errors()}
            )
        )
        
    except ValueError as exc:
        # 值错误
        log_error(exc, "值错误")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=error_response(
                message=f"数据错误: {str(exc)}",
                code=400
            )
        )
        
    except Exception as exc:
        # 其他未知错误
        log_error(exc, "未知错误")
        
        # 开发环境返回详细错误信息
        import os
        is_dev = os.getenv("ENV", "production") == "development"
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_response(
                message=ErrorMessages.SERVER_ERROR,
                code=500,
                data={
                    "error": str(exc),
                    "traceback": traceback.format_exc() if is_dev else None
                }
            )
        )


class CustomHTTPException(Exception):
    """自定义HTTP异常"""
    def __init__(self, status_code: int, message: str, data: any = None):
        self.status_code = status_code
        self.message = message
        self.data = data
        super().__init__(self.message)
