
from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # Connected database

    db_host: str = "localhost"
    db_port: int = Field(default=5432, ge=1, le=65535)
    db_name: str = "shop"
    db_user: str = "sqlagent_reader"
    db_password: SecretStr
    db_ssl_mode: str = "require"
    db_timeout: int = Field(default=30, gt=0)
    background_jobs_enabled: bool = True

    sql_max_rows: int = Field(
        default=300,
        ge=1,
        le=10000
    )

    # User-supplied databases

    # Generate with: python -c "from cryptography.fernet import Fernet;
    # print(Fernet.generate_key().decode())"
    credentials_encryption_key: SecretStr | None = None

    # Only for local development: lets users reach localhost and private IPs.
    allow_private_db_hosts: bool = False

    # Application database

    app_db_host: str = "localhost"
    app_db_port: int = 5432
    app_db_name: str = "sqlagent_app"
    app_db_user: str
    app_db_password: SecretStr

    # Authentication

    neon_auth_base_url: str
    neon_auth_jwks_url: str
    neon_auth_algorithm: str
    neon_auth_issuer: str
    neon_auth_audience: str

    # Redis and Celery

    redis_url: str
    celery_broker_url: str
    celery_result_backend: str

    # Security

    cors_origins: str = "http://localhost:3000"

    rate_limit_enabled: bool = True

    rate_limit_requests: int = Field(
        default=20,
        ge=1
    )

    rate_limit_window: int = Field(
        default=60,
        ge=1
    )

    max_request_bytes: int = Field(
        default=65536,
        ge=1024
    )

    @property
    def allowed_origins(self) -> list[str]:

        return [
            # Browsers never send a trailing slash in Origin.
            origin.strip().rstrip("/")
            for origin in self.cors_origins.split(",")
            if origin.strip()
        ]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:

    return Settings()
