"""杂草物种知识库模型"""
from datetime import datetime

from sqlalchemy import Column, Integer, String, Text, DateTime

from app.database import Base


class WeedSpecies(Base):
    __tablename__ = "weed_species"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name_cn = Column(String(50), nullable=False, comment="中文名")
    name_en = Column(String(100), nullable=False, comment="英文名")
    name_latin = Column(String(100), nullable=True, comment="拉丁学名")
    family = Column(String(50), nullable=True, comment="科属")
    description = Column(Text, nullable=True, comment="形态特征描述")
    harm_description = Column(Text, nullable=True, comment="危害说明")
    control_methods = Column(Text, nullable=True, comment="防治建议")
    image_url = Column(String(255), nullable=True, comment="代表图片路径")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
