"""用户模型"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Enum, DateTime
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, index=True, comment="用户名")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    role = Column(
        Enum("admin", "researcher", "farmer", "tech", name="user_role"),
        default="farmer",
        nullable=False,
        comment="角色",
    )
    phone = Column(String(20), nullable=True, comment="手机号")
    email = Column(String(100), nullable=True, comment="邮箱")
    avatar_url = Column(String(255), nullable=True, comment="头像路径")
    status = Column(Integer, default=1, comment="状态: 1启用 0禁用")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    # 关联
    images = relationship("Image", back_populates="user", lazy="dynamic")
    fields = relationship("Field", back_populates="user", lazy="dynamic")
    alerts = relationship("Alert", back_populates="user", lazy="dynamic")
    alert_settings = relationship("AlertSetting", back_populates="user", lazy="dynamic")
