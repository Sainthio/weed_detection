"""统计看板路由"""
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.image import Image
from app.models.detection import Detection
from app.models.field import Field
from app.models.alert import Alert
from app.models.user import User
from app.core.deps import get_current_user
from app.utils.response import success

router = APIRouter(prefix="/stats", tags=["统计看板"])


@router.get("/overview")
def get_overview(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """总览统计"""
    image_count = db.query(func.count(Image.id)).filter(Image.user_id == current_user.id).scalar()
    done_count = db.query(func.count(Image.id)).filter(
        Image.user_id == current_user.id, Image.status == "done"
    ).scalar()
    detection_count = (
        db.query(func.count(Detection.id))
        .join(Image, Detection.image_id == Image.id)
        .filter(Image.user_id == current_user.id)
        .scalar()
    )
    field_count = db.query(func.count(Field.id)).filter(Field.user_id == current_user.id).scalar()
    alert_count = db.query(func.count(Alert.id)).filter(
        Alert.user_id == current_user.id, Alert.is_read == False
    ).scalar()

    return success(data={
        "image_count": image_count or 0,
        "done_count": done_count or 0,
        "detection_count": detection_count or 0,
        "field_count": field_count or 0,
        "unread_alert_count": alert_count or 0,
    })


@router.get("/trend")
def get_trend(
    days: int = Query(7, ge=1, le=90),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """检测趋势（按天统计）"""
    start_date = datetime.now() - timedelta(days=days)
    rows = (
        db.query(
            func.date(Image.upload_time).label("date"),
            func.count(Image.id).label("count"),
        )
        .filter(Image.user_id == current_user.id, Image.upload_time >= start_date)
        .group_by(func.date(Image.upload_time))
        .order_by(func.date(Image.upload_time))
        .all()
    )

    return success(data=[{"date": str(r.date), "count": r.count} for r in rows])


@router.get("/weed_distribution")
def get_weed_distribution(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """杂草种类分布"""
    rows = (
        db.query(
            Detection.class_name,
            func.count(Detection.id).label("count"),
        )
        .join(Image, Detection.image_id == Image.id)
        .filter(Image.user_id == current_user.id)
        .group_by(Detection.class_name)
        .order_by(func.count(Detection.id).desc())
        .all()
    )

    return success(data=[{"class_name": r.class_name, "count": r.count} for r in rows])


@router.get("/field/{field_id}")
def get_field_stats(
    field_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """地块级统计：杂草分布 + 检测趋势 + 最近检测记录"""
    # 验证地块归属
    field = db.query(Field).filter(Field.id == field_id, Field.user_id == current_user.id).first()
    if not field:
        return success(data=None, message="地块不存在")

    # 该地块所有图像
    field_images = db.query(Image).filter(Image.field_id == field_id).all()
    image_ids = [img.id for img in field_images]

    if not image_ids:
        return success(data={
            "field": {"id": field.id, "name": field.name, "location": field.location, "area": field.area},
            "total_images": 0,
            "total_detections": 0,
            "weed_distribution": [],
            "detection_trend": [],
            "recent_detections": [],
        })

    # 杂草种类分布
    weed_dist = (
        db.query(Detection.class_name, func.count(Detection.id).label("count"))
        .filter(Detection.image_id.in_(image_ids))
        .group_by(Detection.class_name)
        .order_by(func.count(Detection.id).desc())
        .all()
    )

    # 检测趋势（按天）
    trend = (
        db.query(
            func.date(Image.upload_time).label("date"),
            func.count(Image.id).label("count"),
        )
        .filter(Image.id.in_(image_ids), Image.status == "done")
        .group_by(func.date(Image.upload_time))
        .order_by(func.date(Image.upload_time))
        .all()
    )

    # 最近10条检测记录
    recent = (
        db.query(Detection)
        .filter(Detection.image_id.in_(image_ids))
        .order_by(Detection.detect_time.desc())
        .limit(10)
        .all()
    )

    total_det = db.query(func.count(Detection.id)).filter(Detection.image_id.in_(image_ids)).scalar() or 0

    return success(data={
        "field": {"id": field.id, "name": field.name, "location": field.location, "area": field.area},
        "total_images": len(field_images),
        "total_detections": total_det,
        "weed_distribution": [{"class_name": r.class_name, "count": r.count} for r in weed_dist],
        "detection_trend": [{"date": str(r.date), "count": r.count} for r in trend],
        "recent_detections": [
            {"id": d.id, "image_id": d.image_id, "class_name": d.class_name,
             "confidence": d.confidence, "detect_time": str(d.detect_time)}
            for d in recent
        ],
    })
