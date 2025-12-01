"""
日志系统配置
提供统一的日志记录功能
"""
import logging
import os
from pathlib import Path
from datetime import datetime

# 日志目录
LOG_DIR = Path(__file__).resolve().parent.parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)

# 日志文件路径
LOG_FILE = LOG_DIR / f"bittrade_{datetime.now().strftime('%Y%m%d')}.log"


def setup_logger(name: str = "bittrade", level: int = logging.INFO) -> logging.Logger:
    """
    设置日志记录器
    
    Args:
        name: 日志记录器名称
        level: 日志级别
        
    Returns:
        配置好的日志记录器
    """
    logger = logging.getLogger(name)
    
    # 避免重复添加handler
    if logger.handlers:
        return logger
    
    logger.setLevel(level)
    
    # 日志格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # 文件处理器
    file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
    file_handler.setLevel(level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)
    
    return logger


# 创建默认日志记录器
logger = setup_logger()


def log_api_request(endpoint: str, method: str, params: dict = None):
    """记录API请求"""
    logger.info(f"API请求: {method} {endpoint} - 参数: {params}")


def log_api_response(endpoint: str, status_code: int, duration: float):
    """记录API响应"""
    logger.info(f"API响应: {endpoint} - 状态码: {status_code} - 耗时: {duration:.2f}s")


def log_error(error: Exception, context: str = ""):
    """记录错误信息"""
    logger.error(f"错误发生 [{context}]: {type(error).__name__} - {str(error)}", exc_info=True)


def log_backtest_start(stock_code: str, strategy_name: str):
    """记录回测开始"""
    logger.info(f"开始回测 - 股票: {stock_code}, 策略: {strategy_name}")


def log_backtest_complete(stock_code: str, strategy_name: str, duration: float, return_rate: float):
    """记录回测完成"""
    logger.info(f"回测完成 - 股票: {stock_code}, 策略: {strategy_name}, "
                f"耗时: {duration:.2f}s, 收益率: {return_rate:.2%}")
