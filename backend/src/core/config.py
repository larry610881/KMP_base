# -*- coding: utf-8 -*-
import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Knowledge Management Platform"
    API_V1_STR: str = "/api/v1"

    # Storage
    UPLOAD_DIR: str = os.getenv("UPLOAD_DIR", os.path.join(os.getcwd(), "storage_backend"))

    # Database
    # Default to sqlite for local dev, but support Env Var for Docker/Prod
    SQLALCHEMY_DATABASE_URI: str = os.getenv("DATABASE_URL", "sqlite:///./km_platform.db")

    # JWT Settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Bootstrap
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "admin123")

    model_config = {"case_sensitive": True}


settings = Settings()
