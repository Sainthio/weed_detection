"""图像模型"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship

from app.database import Base


class Image(Base):
    __tablename__ = "images"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="上传用户")
    field_id = Column(Integer, ForeignKey("fields.id"), nullable=True, comment="关联地块")
    original_url = Column(String(255), nullable=False, comment="原始图片路径")
    result_url = Column(String(255), nullable=True, comment="检测结果图路径")
    upload_time = Column(DateTime, default=datetime.now, comment="上传时间")
    status = Column(
        Enum("pending", "done", "failed", name="image_status"),
        default="pending",
        nullable=False,
        comment="检测状态",
    )

    # 关联
    user = relationship("User", back_populates="images")
    detections = relationship("Detection", back_populates="image", cascade="all, delete-orphan")
