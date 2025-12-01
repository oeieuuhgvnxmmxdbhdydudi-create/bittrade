from sqlalchemy import Column, Integer, String, Text, DateTime
from datetime import datetime
from ..database import Base


class Strategy(Base):
    """策略配置表"""
    __tablename__ = "strategies"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False)  # 策略名称
    type = Column(String(50), nullable=False)                 # 策略类型
    params = Column(Text)                                     # 策略参数（JSON）
    code = Column(Text)                                       # 策略代码（自定义策略）
    description = Column(Text)                                # 策略描述
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)
