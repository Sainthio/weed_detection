"""田间地块路由"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.field import Field
from app.models.user import User
from app.core.deps import get_current_user
from app.utils.response import success, success_list, error

from pydantic import BaseModel, Field as PydField
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/fields", tags=["田间管理"])


class FieldCreate(BaseModel):
    name: str = PydField(..., max_length=100)
    location: Optional[str] = PydField(None, max_length=255)
    area: Optional[float] = None
    crop_type: str = PydField("棉花", max_length=50)
    description: Optional[str] = None


class FieldUpdate(BaseModel):
    name: Optional[str] = PydField(None, max_length=100)
    location: Optional[str] = PydField(None, max_length=255)
    area: Optional[float] = None
    crop_type: Optional[str] = PydField(None, max_length=50)
    description: Optional[str] = None


class FieldInfo(BaseModel):
    id: int
    user_id: int
    name: str
    location: Optional[str] = None
    area: Optional[float] = None
    crop_type: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


@router.get("")
def list_fields(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前用户的地块列表"""
    fields = db.query(Field).filter(Field.user_id == current_user.id).order_by(Field.created_at.desc()).all()
    return success(data=[FieldInfo.model_validate(f).model_dump() for f in fields])


@router.post("")
def create_field(
    req: FieldCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建地块"""
    field = Field(
        user_id=current_user.id,
        name=req.name,
        location=req.location,
        area=req.area,
        crop_type=req.crop_type,
        description=req.description,
    )
    db.add(field)
    db.commit()
    db.refresh(field)
    return success(data=FieldInfo.model_validate(field).model_dump(), message="创建成功")


@router.put("/{field_id}")
def update_field(
    field_id: int,
    req: FieldUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新地块"""
    field = db.query(Field).filter(Field.id == field_id, Field.user_id == current_user.id).first()
    if not field:
        return error("地块不存在", 404)

    for key, val in req.model_dump(exclude_unset=True).items():
        setattr(field, key, val)

    db.commit()
    db.refresh(field)
    return success(data=FieldInfo.model_validate(field).model_dump(), message="更新成功")


@router.delete("/{field_id}")
def delete_field(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除地块"""
    field = db.query(Field).filter(Field.id == field_id, Field.user_id == current_user.id).first()
    if not field:
        return error("地块不存在", 404)

    db.delete(field)
    db.commit()
    return success(message="删除成功")
