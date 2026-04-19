"""
FastAPI 应用入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.config import settings
from app.database import create_tables

# 导入路由模块
from app.routers import auth, users, images, detections, models, fields, stats, weed_species, reports, alerts

# 创建 FastAPI 应用实例
app = FastAPI(
    title="棉花田杂草分类识别系统",
    description="基于 YOLOv8 的棉花田杂草分类识别 Web 系统 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# 配置 CORS（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件目录（用于访问上传图片和检测结果图）
os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.result_dir, exist_ok=True)
os.makedirs(settings.weight_dir, exist_ok=True)

app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")
app.mount("/results", StaticFiles(directory=settings.result_dir), name="results")

# 注册所有路由（统一前缀 /api/v1）
app.include_router(auth.router, prefix="/api/v1")
app.include_router(users.router, prefix="/api/v1")
app.include_router(images.router, prefix="/api/v1")
app.include_router(detections.router, prefix="/api/v1")
app.include_router(models.router, prefix="/api/v1")
app.include_router(fields.router, prefix="/api/v1")
app.include_router(stats.router, prefix="/api/v1")
app.include_router(weed_species.router, prefix="/api/v1")
app.include_router(reports.router, prefix="/api/v1")
app.include_router(alerts.router, prefix="/api/v1")


@app.on_event("startup")
def startup_event():
    """服务启动时自动建表"""
    create_tables()


@app.get("/")
def root():
    """健康检查接口"""
    return {"code": 200, "message": "棉花田杂草分类识别系统运行中", "data": None}


@app.get("/health")
def health_check():
    """服务健康状态"""
    return {"code": 200, "message": "success", "data": {"status": "healthy"}}
