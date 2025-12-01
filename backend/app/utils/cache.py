"""
缓存管理器
提供内存缓存功能，提升数据查询性能
"""
from typing import Any, Optional, Callable
from functools import wraps
from datetime import datetime, timedelta
import hashlib
import json
import threading

from ..utils.logger import logger


class CacheManager:
    """内存缓存管理器"""
    
    def __init__(self):
        self._cache = {}
        self._expire_times = {}
        self._lock = threading.Lock()
    
    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """生成缓存键"""
        key_data = {
            "args": args,
            "kwargs": kwargs
        }
        key_str = f"{prefix}:{json.dumps(key_data, sort_keys=True)}"
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存"""
        with self._lock:
            # 检查是否过期
            if key in self._expire_times:
                if datetime.now() > self._expire_times[key]:
                    self.delete(key)
                    return None
            
            return self._cache.get(key)
    
    def set(self, key: str, value: Any, ttl: int = 300):
        """
        设置缓存
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 过期时间（秒），默认5分钟
        """
        with self._lock:
            self._cache[key] = value
            if ttl > 0:
                self._expire_times[key] = datetime.now() + timedelta(seconds=ttl)
    
    def delete(self, key: str):
        """删除缓存"""
        with self._lock:
            self._cache.pop(key, None)
            self._expire_times.pop(key, None)
    
    def clear(self):
        """清空所有缓存"""
        with self._lock:
            self._cache.clear()
            self._expire_times.clear()
            logger.info("缓存已清空")
    
    def get_stats(self) -> dict:
        """获取缓存统计信息"""
        with self._lock:
            total_items = len(self._cache)
            expired_items = sum(
                1 for key in self._expire_times
                if datetime.now() > self._expire_times[key]
            )
            return {
                "total_items": total_items,
                "active_items": total_items - expired_items,
                "expired_items": expired_items
            }


# 全局缓存实例
cache_manager = CacheManager()


def cache_result(prefix: str = "default", ttl: int = 300):
    """
    缓存装饰器
    
    Args:
        prefix: 缓存键前缀
        ttl: 过期时间（秒）
        
    Example:
        @cache_result(prefix="kline", ttl=600)
        def get_kline_data(stock_code, start_date, end_date):
            # ... 获取数据的代码
            return data
    """
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # 生成缓存键
            cache_key = cache_manager._generate_key(prefix, *args, **kwargs)
            
            # 尝试从缓存获取
            cached_value = cache_manager.get(cache_key)
            if cached_value is not None:
                logger.debug(f"缓存命中: {prefix} - {func.__name__}")
                return cached_value
            
            # 执行函数
            result = func(*args, **kwargs)
            
            # 存入缓存
            cache_manager.set(cache_key, result, ttl)
            logger.debug(f"缓存存储: {prefix} - {func.__name__}")
            
            return result
        
        return wrapper
    return decorator


# 预定义的缓存配置
class CacheConfig:
    """缓存配置"""
    KLINE_DATA_TTL = 600  # K线数据缓存10分钟
    STOCK_LIST_TTL = 3600  # 股票列表缓存1小时
    STRATEGY_LIST_TTL = 300  # 策略列表缓存5分钟
    BACKTEST_RESULT_TTL = 1800  # 回测结果缓存30分钟
