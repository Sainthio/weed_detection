"""检测结果模型"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship

from app.database import Base


class Detection(Base):
    __tablename__ = "detections"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    image_id = Column(Integer, ForeignKey("images.id"), nullable=False, comment="关联图像")
    model_id = Column(Integer, ForeignKey("models.id"), nullable=True, comment="使用的模型")
    class_name = Column(String(50), nullable=False, comment="杂草类别名称")
    confidence = Column(Float, nullable=False, comment="置信度")
    bbox_x = Column(Float, nullable=False, comment="边界框X")
    bbox_y = Column(Float, nullable=False, comment="边界框Y")
    bbox_w = Column(Float, nullable=False, comment="边界框宽")
    bbox_h = Column(Float, nullable=False, comment="边界框高")
    detect_time = Column(DateTime, default=datetime.now, comment="检测时间")

    # 关联
    image = relationship("Image", back_populates="detections")
