"""
数据库连接模块，配置 SQLAlchemy 引擎和会话工厂
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# 创建同步数据库引擎
engine = create_engine(
    settings.database_url,
    pool_pre_ping=True,       # 连接前检测是否存活
    pool_recycle=3600,        # 1小时回收连接，防止断连
    echo=settings.app_debug,      # debug 模式下打印 SQL
)

# 会话工厂
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# ORM 基类，所有模型都继承此类
Base = declarative_base()


def get_db():
    """
    FastAPI 依赖注入：获取数据库会话
    使用 yield 确保请求结束后自动关闭连接
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    """创建所有数据库表（开发用，生产环境用迁移工具）"""
    Base.metadata.create_all(bind=engine)
