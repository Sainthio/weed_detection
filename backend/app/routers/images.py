"""图像路由：上传 / 列表 / 删除"""
import os
import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.image import Image
from app.models.field import Field
from app.models.user import User
from app.schemas.image import ImageInfo
from app.core.deps import get_current_user
from app.utils.response import success, success_list, error

router = APIRouter(prefix="/images", tags=["图像管理"])

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def _image_to_dict(image: Image, db: Session) -> dict:
    """将 Image ORM 对象转为带 field_name 的字典"""
    data = ImageInfo.model_validate(image).model_dump()
    if image.field_id:
        field = db.query(Field).filter(Field.id == image.field_id).first()
        data["field_name"] = field.name if field else None
    return data


@router.post("/upload")
def upload_image(
    file: UploadFile = File(...),
    field_id: int = Query(None, description="关联地块ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传图片"""
    # 检查文件类型
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return error("不支持的图片格式，仅支持 jpg/png/bmp/webp", 400)

    # 生成唯一文件名
    unique_name = f"{uuid.uuid4().hex}{ext}"
    save_path = os.path.join(settings.upload_dir, unique_name)

    # 保存文件
    with open(save_path, "wb") as f:
        content = file.file.read()
        f.write(content)

    # 写入数据库
    image = Image(
        user_id=current_user.id,
        field_id=field_id,
        original_url=f"/uploads/{unique_name}",
    )
    db.add(image)
    db.commit()
    db.refresh(image)

    return success(data=_image_to_dict(image, db), message="上传成功")


@router.get("")
def list_images(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str = Query(None, description="筛选状态: pending/done/failed"),
    field_id: int = Query(None, description="筛选地块"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取图像列表（当前用户的）"""
    query = db.query(Image).filter(Image.user_id == current_user.id)
    if status:
        query = query.filter(Image.status == status)
    if field_id:
        query = query.filter(Image.field_id == field_id)

    total = query.count()
    items = query.order_by(Image.upload_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

    return success_list(
        items=[_image_to_dict(i, db) for i in items],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.delete("/{image_id}")
def delete_image(
    image_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """删除图片"""
    image = db.query(Image).filter(Image.id == image_id).first()
    if not image:
        return error("图片不存在", 404)
    if image.user_id != current_user.id and current_user.role != "admin":
        return error("无权限删除此图片", 403)

    # 删除本地文件
    for url in [image.original_url, image.result_url]:
        if url:
            filepath = url.lstrip("/")
            if os.path.exists(filepath):
                os.remove(filepath)

    db.delete(image)
    db.commit()
    return success(message="删除成功")
