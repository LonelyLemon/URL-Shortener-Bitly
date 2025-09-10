from pathlib import Path
from pydantic import PostgresDsn, computed_field
from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.core.constants import Environment

BASE_DIR = Path(__file__).resolve().parents[3]


class Settings(BaseSettings):

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env", env_ignore_empty=True, extra="ignore"
    )

    APP_KEY: str = "8vspadHdnhnuLnZaxYKu340VWx1JF9arcFGi1BUoxvoysmCcXarKdbcvD"
    ENVIRONMENT: Environment = Environment.LOCAL

    POSTGRES_DB: str
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_HOST: str
    POSTGRES_PORT: int
    SQLALCHEMY_DATABASE_URL: str

    OPENAI_API_KEY: str
    OPENAI_API_URL: str = "https://api.openai.com/v1"

    DATABASE_POOL_SIZE: int = 16
    DATABASE_POOL_TTL: int = 60 * 20  # 20 minutes
    DATABASE_POOL_PRE_PING: bool = True

    TRUST_COOKIE: str
    TRUST_AUD: str
    TRUST_TTL_SEC: int = 30 * 24 * 3600 # 30 days

    CORS_ORIGINS: list[str] = [
            "http://127.0.0.1:5173",
            "http://localhost:5173",
            "https://chatbot-ai.duckdns.org"
        ]
    CORS_ORIGINS_REGEX: str | None = None
    CORS_HEADERS: list[str] = ["*"]

    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379

    # Session
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRES: int = 86400
    REFRESH_TOKEN_EXPIRES: int = 30

    @computed_field  # type: ignore[prop-decorator]
    @property
    def ASYNC_DATABASE_URI(self) -> PostgresDsn:
        return MultiHostUrl.build(
            scheme="postgresql+asyncpg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_HOST,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )


settings = Settings()
