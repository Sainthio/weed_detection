"""图像相关 Pydantic Schema"""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class ImageInfo(BaseModel):
    """图像信息"""
    id: int
    user_id: int
    field_id: Optional[int] = None
    field_name: Optional[str] = None
    original_url: str
    result_url: Optional[str] = None
    upload_time: datetime
    status: str

    model_config = {"from_attributes": True}
