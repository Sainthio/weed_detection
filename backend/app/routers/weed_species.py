"""杂草知识库路由"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.weed_species import WeedSpecies
from app.models.user import User
from app.core.deps import get_current_user, require_admin
from app.utils.response import success, error

from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/weed-species", tags=["杂草知识库"])


class WeedSpeciesInfo(BaseModel):
    id: int
    name_cn: str
    name_en: str
    name_latin: Optional[str] = None
    family: Optional[str] = None
    description: Optional[str] = None
    harm_description: Optional[str] = None
    control_methods: Optional[str] = None
    image_url: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class WeedSpeciesCreate(BaseModel):
    name_cn: str = Field(..., max_length=50)
    name_en: str = Field(..., max_length=100)
    name_latin: Optional[str] = Field(None, max_length=100)
    family: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None
    harm_description: Optional[str] = None
    control_methods: Optional[str] = None
    image_url: Optional[str] = Field(None, max_length=255)


class WeedSpeciesUpdate(WeedSpeciesCreate):
    name_cn: Optional[str] = Field(None, max_length=50)
    name_en: Optional[str] = Field(None, max_length=100)


@router.get("")
def list_weed_species(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取杂草物种列表"""
    species = db.query(WeedSpecies).order_by(WeedSpecies.id).all()
    return success(data=[WeedSpeciesInfo.model_validate(s).model_dump() for s in species])


@router.get("/{species_id}")
def get_weed_species(
    species_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取杂草物种详情"""
    species = db.query(WeedSpecies).filter(WeedSpecies.id == species_id).first()
    if not species:
        return error("杂草物种不存在", 404)
    return success(data=WeedSpeciesInfo.model_validate(species).model_dump())


@router.post("")
def create_weed_species(
    req: WeedSpeciesCreate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """新增杂草物种（仅管理员）"""
    species = WeedSpecies(**req.model_dump())
    db.add(species)
    db.commit()
    db.refresh(species)
    return success(data=WeedSpeciesInfo.model_validate(species).model_dump(), message="创建成功")


@router.put("/{species_id}")
def update_weed_species(
    species_id: int,
    req: WeedSpeciesUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """编辑杂草物种（仅管理员）"""
    species = db.query(WeedSpecies).filter(WeedSpecies.id == species_id).first()
    if not species:
        return error("杂草物种不存在", 404)

    for key, val in req.model_dump(exclude_unset=True).items():
        setattr(species, key, val)

    db.commit()
    db.refresh(species)
    return success(data=WeedSpeciesInfo.model_validate(species).model_dump(), message="更新成功")
