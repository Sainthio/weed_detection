"""AI模型管理模型"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean

from app.database import Base


class Model(Base):
    __tablename__ = "models"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="模型名称")
    version = Column(String(50), nullable=True, comment="版本号")
    model_type = Column(String(50), default="yolov8", comment="模型类型")
    weight_path = Column(String(255), nullable=False, comment="权重文件路径")
    map50 = Column(Float, nullable=True, comment="mAP@0.5")
    map50_95 = Column(Float, nullable=True, comment="mAP@0.5:0.95")
    description = Column(Text, nullable=True, comment="模型描述")
    is_active = Column(Boolean, default=False, comment="是否为当前激活模型")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
