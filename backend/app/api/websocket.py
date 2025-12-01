"""
WebSocket实时数据推送
支持实时股票数据推送
"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, List
import asyncio
import json
from datetime import datetime

from ..utils.logger import logger
from ..datasources import AKShareDataSource

router = APIRouter()


class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, stock_code: str):
        """建立连接"""
        await websocket.accept()
        if stock_code not in self.active_connections:
            self.active_connections[stock_code] = []
        self.active_connections[stock_code].append(websocket)
        logger.info(f"WebSocket连接建立: {stock_code}")
    
    def disconnect(self, websocket: WebSocket, stock_code: str):
        """断开连接"""
        if stock_code in self.active_connections:
            self.active_connections[stock_code].remove(websocket)
            if not self.active_connections[stock_code]:
                del self.active_connections[stock_code]
        logger.info(f"WebSocket连接断开: {stock_code}")
    
    async def broadcast(self, stock_code: str, message: dict):
        """广播消息给所有订阅该股票的客户端"""
        if stock_code in self.active_connections:
            for connection in self.active_connections[stock_code]:
                try:
                    await connection.send_json(message)
                except Exception as e:
                    logger.error(f"发送消息失败: {e}")


manager = ConnectionManager()


@router.websocket("/ws/realtime/{stock_code}")
async def websocket_realtime_endpoint(websocket: WebSocket, stock_code: str):
    """
    实时数据WebSocket端点
    向客户端推送实时股票数据
    """
    await manager.connect(websocket, stock_code)
    
    try:
        # 启动实时数据推送任务
        task = asyncio.create_task(push_realtime_data(stock_code))
        
        # 保持连接并接收客户端消息
        while True:
            data = await websocket.receive_text()
            # 可以处理客户端发来的命令
            command = json.loads(data)
            
            if command.get("action") == "ping":
                await websocket.send_json({"type": "pong", "timestamp": datetime.now().isoformat()})
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, stock_code)
        task.cancel()
    except Exception as e:
        logger.error(f"WebSocket错误: {e}")
        manager.disconnect(websocket, stock_code)
        if 'task' in locals():
            task.cancel()


async def push_realtime_data(stock_code: str):
    """
    推送实时数据
    模拟实时数据推送（生产环境应连接真实数据源）
    """
    datasource = AKShareDataSource()
    
    while True:
        try:
            # 获取最新数据（这里简化为每5秒获取一次）
            # 实际应该连接实时数据源如WebSocket行情接口
            
            # 模拟实时数据
            realtime_data = {
                "type": "realtime",
                "stock_code": stock_code,
                "timestamp": datetime.now().isoformat(),
                "data": {
                    "price": 10.50,  # 实际应从数据源获取
                    "change": 0.05,
                    "change_percent": 0.48,
                    "volume": 1000000,
                    "amount": 10500000
                }
            }
            
            # 广播给所有订阅该股票的客户端
            await manager.broadcast(stock_code, realtime_data)
            
            # 每5秒更新一次
            await asyncio.sleep(5)
            
        except Exception as e:
            logger.error(f"推送数据失败: {e}")
            await asyncio.sleep(5)


@router.get("/ws/status")
def get_websocket_status():
    """获取WebSocket连接状态"""
    return {
        "active_stocks": list(manager.active_connections.keys()),
        "total_connections": sum(len(connections) for connections in manager.active_connections.values())
    }
