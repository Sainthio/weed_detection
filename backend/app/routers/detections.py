"""杂草检测路由"""
import os
from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.image import Image
from app.models.detection import Detection
from app.models.model import Model as AIModel
from app.models.alert import Alert, AlertSetting
from app.models.user import User
from app.core.deps import get_current_user
from app.utils.response import success, success_list, error

from pydantic import BaseModel
from typing import Optional, List

router = APIRouter(tags=["杂草检测"])

# 英文类名 → 中文类名映射表（与 dataset.yaml 中 class_id 顺序一致）
WEED_NAME_EN2CN = {
    "Carpetweeds": "铺地锦",
    "Crabgrass": "马唐",
    "Eclipta": "鳢肠",
    "Goosegrass": "牛筋草",
    "Morningglory": "牵牛花",
    "Nutsedge": "香附子",
    "PalmerAmaranth": "长芒苋",
    "Palmer Amaranth": "长芒苋",
    "PricklySida": "黄花稔",
    "Prickly Sida": "黄花稔",
    "Purslane": "马齿苋",
    "Ragweed": "豚草",
    "Sicklepod": "决明",
    "SpottedSpurge": "斑地锦",
    "Spotted Spurge": "斑地锦",
}


def _to_chinese(en_name: str) -> str:
    """将英文杂草类名转换为中文，未找到则返回原名"""
    return WEED_NAME_EN2CN.get(en_name, en_name)


class DetectionInfo(BaseModel):
    id: int
    image_id: int
    model_id: Optional[int] = None
    class_name: str
    confidence: float
    bbox_x: float
    bbox_y: float
    bbox_w: float
    bbox_h: float
    detect_time: datetime

    model_config = {"from_attributes": True}


def _check_and_create_alert(db: Session, image: Image, weed_count: int, user_id: int, class_names: list):
    """检测完成后检查是否需要触发预警（密度预警 + 高危杂草预警）"""
    # 高危杂草列表（入侵性强、危害大的杂草）
    HARMFUL_WEEDS = {"长芒苋", "豚草", "牵牛花", "马唐", "香附子"}

    # ---- 1. 密度预警 ----
    setting = db.query(AlertSetting).filter(
        AlertSetting.user_id == user_id,
        AlertSetting.enabled == True,
        (AlertSetting.field_id == image.field_id) | (AlertSetting.field_id == None),
    ).first()

    threshold = setting.density_threshold if setting else 5

    if weed_count >= threshold:
        # 生成详细消息
        class_counts = {}
        for cn in class_names:
            class_counts[cn] = class_counts.get(cn, 0) + 1
        detail = "、".join([f"{k}{v}株" for k, v in class_counts.items()])

        field_info = ""
        if image.field_id:
            from app.models.field import Field
            field = db.query(Field).filter(Field.id == image.field_id).first()
            if field:
                field_info = f"【{field.name}】"

        alert = Alert(
            field_id=image.field_id,
            user_id=user_id,
            image_id=image.id,
            alert_type="density",
            weed_count=weed_count,
            threshold=threshold,
            message=f"{field_info}检测到 {weed_count} 株杂草（{detail}），超过密度阈值 {threshold}，建议及时处理",
        )
        db.add(alert)

    # ---- 2. 高危杂草预警 ----
    harmful_found = set(class_names) & HARMFUL_WEEDS
    if harmful_found:
        harmful_list = "、".join(harmful_found)
        field_info = ""
        if image.field_id:
            from app.models.field import Field
            field = db.query(Field).filter(Field.id == image.field_id).first()
            if field:
                field_info = f"【{field.name}】"

        alert = Alert(
            field_id=image.field_id,
            user_id=user_id,
            image_id=image.id,
            alert_type="harmful",
            weed_count=len(harmful_found),
            threshold=0,
            message=f"{field_info}检测到高危杂草：{harmful_list}，这些杂草入侵性强、危害大，建议立即采取防治措施",
        )
        db.add(alert)

    db.commit()


@router.post("/detect/{image_id}")
def detect_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """对指定图像执行杂草检测"""
    # 查找图像
    image = db.query(Image).filter(Image.id == image_id).first()
    if not image:
        return error("图片不存在", 404)
    if image.user_id != current_user.id and current_user.role != "admin":
        return error("无权限操作此图片", 403)

    # 获取当前激活模型
    active_model = db.query(AIModel).filter(AIModel.is_active == True).first()
    if not active_model:
        return error("没有可用的检测模型，请先上传并激活模型", 400)

    # 检查权重文件
    weight_path = active_model.weight_path
    if not os.path.exists(weight_path):
        return error(f"模型权重文件不存在: {weight_path}", 400)

    # 获取原图路径
    img_path = image.original_url.lstrip("/")
    if not os.path.exists(img_path):
        return error("原始图片文件不存在", 400)

    try:
        # 加载 YOLO 模型并执行推理
        from ultralytics import YOLO
        model = YOLO(weight_path)
        results = model(img_path, conf=0.25)

        # 保存检测结果图
        result_filename = f"det_{image_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
        result_path = os.path.join(settings.result_dir, result_filename)
        results[0].save(result_path)

        # 删除旧的检测结果
        db.query(Detection).filter(Detection.image_id == image_id).delete()

        # 解析检测结果并写入数据库
        detections = []
        boxes = results[0].boxes
        if boxes is not None and len(boxes) > 0:
            for box in boxes:
                x, y, w, h = box.xywh[0].tolist()
                cls_id = int(box.cls[0].item())
                conf = float(box.conf[0].item())
                cls_en = results[0].names.get(cls_id, f"unknown_{cls_id}")
                cls_name = _to_chinese(cls_en)

                det = Detection(
                    image_id=image_id,
                    model_id=active_model.id,
                    class_name=cls_name,
                    confidence=round(conf, 4),
                    bbox_x=round(x, 2),
                    bbox_y=round(y, 2),
                    bbox_w=round(w, 2),
                    bbox_h=round(h, 2),
                )
                db.add(det)
                detections.append(det)

        # 更新图像状态
        image.result_url = f"/results/{result_filename}"
        image.status = "done"
        db.commit()

        # 刷新获取 id
        for d in detections:
            db.refresh(d)

        # 检查预警（密度 + 高危杂草）
        detected_classes = [d.class_name for d in detections]
        _check_and_create_alert(db, image, len(detections), current_user.id, detected_classes)

        return success(data={
            "image_id": image_id,
            "result_url": image.result_url,
            "weed_count": len(detections),
            "detections": [DetectionInfo.model_validate(d).model_dump() for d in detections],
        })

    except ImportError:
        return error("未安装 ultralytics 库，请先安装", 500)
    except Exception as e:
        image.status = "failed"
        db.commit()
        return error(f"检测失败: {str(e)}", 500)


@router.get("/detections")
def list_detections(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取当前用户的所有检测结果"""
    query = (
        db.query(Detection)
        .join(Image, Detection.image_id == Image.id)
        .filter(Image.user_id == current_user.id)
    )
    total = query.count()
    items = query.order_by(Detection.detect_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return success_list(
        items=[DetectionInfo.model_validate(d).model_dump() for d in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/detections/{image_id}")
def get_detections_by_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取某张图片的检测结果"""
    image = db.query(Image).filter(Image.id == image_id).first()
    if not image:
        return error("图片不存在", 404)
    if image.user_id != current_user.id and current_user.role != "admin":
        return error("无权限查看", 403)

    detections = db.query(Detection).filter(Detection.image_id == image_id).all()
    return success(data={
        "image_id": image_id,
        "result_url": image.result_url,
        "status": image.status,
        "weed_count": len(detections),
        "detections": [DetectionInfo.model_validate(d).model_dump() for d in detections],
    })
