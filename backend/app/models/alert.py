"""预警相关模型"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from app.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    field_id = Column(Integer, ForeignKey("fields.id"), nullable=True, comment="关联地块")
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="所属用户")
    image_id = Column(Integer, ForeignKey("images.id"), nullable=True, comment="触发图像")
    alert_type = Column(String(50), default="density", comment="预警类型")
    weed_count = Column(Integer, default=0, comment="杂草检出数量")
    threshold = Column(Integer, default=5, comment="预警阈值")
    message = Column(Text, nullable=True, comment="预警描述")
    is_read = Column(Boolean, default=False, comment="是否已读")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")

    # 关联
    user = relationship("User", back_populates="alerts")


class AlertSetting(Base):
    __tablename__ = "alert_settings"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="用户")
    field_id = Column(Integer, ForeignKey("fields.id"), nullable=True, comment="关联地块")
    density_threshold = Column(Integer, default=5, comment="杂草数量阈值")
    enabled = Column(Boolean, default=True, comment="是否启用")

    # 关联
    user = relationship("User", back_populates="alert_settings")
