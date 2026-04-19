"""认证路由：登录 / 注册"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import LoginRequest, RegisterRequest, TokenResponse, UserInfo
from app.utils.security import hash_password, verify_password, create_access_token
from app.utils.response import success, error

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/login")
def login(req: LoginRequest, db: Session = Depends(get_db)):
    """用户登录"""
    user = db.query(User).filter(User.username == req.username).first()
    if not user or not verify_password(req.password, user.password_hash):
        return error(401, "用户名或密码错误")
    if user.status == 0:
        return error(403, "账号已被禁用")

    token = create_access_token(data={"sub": user.id})
    return success(data={
        "access_token": token,
        "token_type": "bearer",
        "user": UserInfo.model_validate(user).model_dump(),
    })


@router.post("/register")
def register(req: RegisterRequest, db: Session = Depends(get_db)):
    """用户注册"""
    # 检查用户名唯一
    exists = db.query(User).filter(User.username == req.username).first()
    if exists:
        return error(400, "用户名已存在")

    user = User(
        username=req.username,
        password_hash=hash_password(req.password),
        phone=req.phone,
        email=req.email,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return success(data=UserInfo.model_validate(user).model_dump(), message="注册成功")
