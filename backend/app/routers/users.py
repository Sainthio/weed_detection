"""用户路由：个人信息查看与更新"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserInfo, UserUpdate
from app.core.deps import get_current_user
from app.utils.security import hash_password
from app.utils.response import success, error

router = APIRouter(prefix="/users", tags=["用户"])


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return success(data=UserInfo.model_validate(current_user).model_dump())


@router.put("/{user_id}")
def update_user(
    user_id: int,
    req: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """更新用户信息（只能改自己，admin可改所有人）"""
    if current_user.id != user_id and current_user.role != "admin":
        return error(403, "无权限修改他人信息")

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return error(404, "用户不存在")

    # 更新字段
    if req.phone is not None:
        user.phone = req.phone
    if req.email is not None:
        user.email = req.email
    if req.avatar_url is not None:
        user.avatar_url = req.avatar_url
    if req.password:
        user.password_hash = hash_password(req.password)

    db.commit()
    db.refresh(user)
    return success(data=UserInfo.model_validate(user).model_dump(), message="更新成功")
