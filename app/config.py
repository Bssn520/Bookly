import os

from pydantic_settings import BaseSettings, SettingsConfigDict


# 获取当前文件 「config.p」 所在的目录路径
current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, ".env")

class Settings(BaseSettings):
    # 项目配置
    DOMAIN: str

    # 数据库
    DATABASE_URL: str

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT 鉴权
    JWT_SECRET: str
    JWT_ALGORITHM: str
    JWT_EXPIRE: int
    REFRESH_TOKEN_EXPIRY: int
    JTI_EXPIRE: int                 # 用于 redis 中撤销指定 jwt

    # 邮箱
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_SERVER: str
    MAIL_PORT: int
    MAIL_FROM_NAME: str
    MAIL_FROM_EMAIL: str
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True

    model_config = SettingsConfigDict(
        env_file=env_path,
        extra="ignore"
    )

Config = Settings()

# Celery 配置
broker_url = Config.REDIS_URL   # 代理 URL
result_backend = Config.REDIS_URL   # 结果 URL
