"""田间地块模型"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Field(Base):
    __tablename__ = "fields"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="所属用户")
    name = Column(String(100), nullable=False, comment="地块名称")
    location = Column(String(255), nullable=True, comment="位置")
    area = Column(Float, nullable=True, comment="面积(亩)")
    crop_type = Column(String(50), default="棉花", comment="作物类型")
    description = Column(Text, nullable=True, comment="描述")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")

    # 关联
    user = relationship("User", back_populates="fields")
