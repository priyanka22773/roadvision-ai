"""All settings in one place, read from environment variables or .env."""
from functools import lru_cache
from typing import Literal

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "RoadVision AI"
    environment: Literal["development", "test", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    database_url: str = "sqlite:///./roadvision.db"
    jwt_secret: str = Field(min_length=32)  # no default on purpose
    token_minutes: int = 60
    storage_dir: str = "data/uploads"
    max_upload_mb: int = 10
    model_path: str = "../ml/best.pt"
    conf_threshold: float = 0.25
    storage_backend: Literal["local", "s3"] = "local"
    s3_bucket: str = ""
    aws_region: str = "ap-south-1"  # credentials are never set here: AWS provides them

    @model_validator(mode="after")
    def check_s3(self):
        if self.storage_backend == "s3" and not self.s3_bucket:
            raise ValueError("S3_BUCKET is required when STORAGE_BACKEND=s3")
        return self


@lru_cache
def get_settings() -> Settings:
    """Read settings once and reuse the same object."""
    return Settings()
