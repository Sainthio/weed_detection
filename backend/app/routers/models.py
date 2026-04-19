"""模型管理路由"""
import os
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.config import settings
from app.database import get_db
from app.models.model import Model
from app.models.user import User
from app.core.deps import get_current_user, require_admin
from app.utils.response import success, error

from pydantic import BaseModel
from typing import Optional
from datetime import datetime

router = APIRouter(prefix="/models", tags=["模型管理"])


class ModelInfo(BaseModel):
    id: int
    name: str
    version: Optional[str] = None
    model_type: Optional[str] = None
    weight_path: str
    map50: Optional[float] = None
    map50_95: Optional[float] = None
    description: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


@router.get("")
def list_models(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """获取模型列表"""
    models = db.query(Model).order_by(Model.created_at.desc()).all()
    return success(data=[ModelInfo.model_validate(m).model_dump() for m in models])


@router.post("/upload")
def upload_model(
    file: UploadFile = File(...),
    name: str = Form(...),
    version: str = Form(None),
    model_type: str = Form("yolov8"),
    map50: float = Form(None),
    map50_95: float = Form(None),
    description: str = Form(None),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """上传模型权重文件（仅管理员）"""
    # 检查文件扩展名
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in {".pt", ".onnx", ".engine"}:
        return error("不支持的模型格式，仅支持 .pt/.onnx/.engine", 400)

    unique_name = f"{uuid.uuid4().hex}{ext}"
    save_path = os.path.join(settings.weight_dir, unique_name)

    with open(save_path, "wb") as f:
        f.write(file.file.read())

    model = Model(
        name=name,
        version=version,
        model_type=model_type,
        weight_path=f"weights/{unique_name}",
        map50=map50,
        map50_95=map50_95,
        description=description,
    )
    db.add(model)
    db.commit()
    db.refresh(model)

    return success(data=ModelInfo.model_validate(model).model_dump(), message="模型上传成功")


@router.put("/{model_id}/activate")
def activate_model(
    model_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin),
):
    """激活指定模型（仅管理员）"""
    model = db.query(Model).filter(Model.id == model_id).first()
    if not model:
        return error("模型不存在", 404)

    # 检查权重文件是否存在
    if not os.path.exists(model.weight_path):
        return error("模型权重文件不存在", 400)

    # 取消所有模型的激活状态
    db.query(Model).update({Model.is_active: False})
    # 激活指定模型
    model.is_active = True
    db.commit()

    return success(message=f"已激活模型: {model.name}")
