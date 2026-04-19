"""
应用配置模块，从 .env 文件读取所有配置项
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # 数据库配置
    db_host: str = "localhost"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    db_name: str = "weed_detection"

    # JWT 配置
    jwt_secret_key: str = "change-this-in-production"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 10080  # 7天

    # 文件存储路径
    upload_dir: str = "uploads"
    result_dir: str = "results"
    weight_dir: str = "weights"

    # 服务配置
    host: str = "0.0.0.0"
    port: int = 8000
    app_debug: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

    @property
    def database_url(self) -> str:
        """拼接 SQLAlchemy 数据库连接 URL"""
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
            f"?charset=utf8mb4"
        )


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例（缓存）"""
    return Settings()


# 全局配置实例
settings = get_settings()
