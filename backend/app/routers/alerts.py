"""预警路由"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.alert import Alert, AlertSetting
from app.models.field import Field
from app.models.image import Image
from app.models.user import User
from app.core.deps import get_current_user
from app.utils.response import success, success_list, error

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/alerts", tags=["预警管理"])


class AlertInfo(BaseModel):
    id: int
    field_id: Optional[int] = None
    field_name: Optional[str] = None
    user_id: int
    image_id: Optional[int] = None
    alert_type: str
    weed_count: int
    threshold: int
    message: Optional[str] = None
    is_read: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertSettingInfo(BaseModel):
    id: int
    user_id: int
    field_id: Optional[int] = None
    density_threshold: int
    enabled: bool

    model_config = {"from_attributes": True}


class AlertSettingCreate(BaseModel):
    field_id: Optional[int] = None
    density_threshold: int = 5
    enabled: bool = True


def _build_alert_info(alert: Alert, db: Session) -> dict:
    """构建包含关联信息的预警数据"""
    data = AlertInfo.model_validate(alert).model_dump()
    # 附加地块名称
    if alert.field_id:
        field = db.query(Field).filter(Field.id == alert.field_id).first()
        data["field_name"] = field.name if field else None
    return data


@router.get("/unread-count")
def get_unread_count(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取未读预警数量"""
    count = db.query(func.count(Alert.id)).filter(
        Alert.user_id == current_user.id,
        Alert.is_read == False,
    ).scalar() or 0
    return success(data={"count": count})


@router.get("")
def list_alerts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    is_read: Optional[bool] = Query(None),
    alert_type: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取预警列表"""
    query = db.query(Alert).filter(Alert.user_id == current_user.id)
    if is_read is not None:
        query = query.filter(Alert.is_read == is_read)
    if alert_type:
        query = query.filter(Alert.alert_type == alert_type)

    total = query.count()
    items = query.order_by(Alert.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return success_list(
        items=[_build_alert_info(a, db) for a in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.put("/batch-read")
def batch_mark_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """批量标记所有未读预警为已读"""
    db.query(Alert).filter(
        Alert.user_id == current_user.id,
        Alert.is_read == False,
    ).update({"is_read": True})
    db.commit()
    return success(message="已全部标记为已读")


@router.put("/{alert_id}/read")
def mark_alert_read(
    alert_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """标记预警已读"""
    alert = db.query(Alert).filter(Alert.id == alert_id, Alert.user_id == current_user.id).first()
    if not alert:
        return error("预警不存在", 404)

    alert.is_read = True
    db.commit()
    return success(message="已标记为已读")


@router.get("/settings")
def get_alert_settings(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取预警设置"""
    settings_list = db.query(AlertSetting).filter(AlertSetting.user_id == current_user.id).all()
    return success(data=[AlertSettingInfo.model_validate(s).model_dump() for s in settings_list])


@router.post("/settings")
def create_or_update_alert_setting(
    req: AlertSettingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """创建或更新预警设置"""
    # 查找是否已有设置
    existing = db.query(AlertSetting).filter(
        AlertSetting.user_id == current_user.id,
        AlertSetting.field_id == req.field_id,
    ).first()

    if existing:
        existing.density_threshold = req.density_threshold
        existing.enabled = req.enabled
        db.commit()
        db.refresh(existing)
        return success(data=AlertSettingInfo.model_validate(existing).model_dump(), message="设置已更新")
    else:
        setting = AlertSetting(
            user_id=current_user.id,
            field_id=req.field_id,
            density_threshold=req.density_threshold,
            enabled=req.enabled,
        )
        db.add(setting)
        db.commit()
        db.refresh(setting)
        return success(data=AlertSettingInfo.model_validate(setting).model_dump(), message="设置已创建")
