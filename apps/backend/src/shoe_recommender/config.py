from pathlib import Path

from pydantic import PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict  # manages app config & env vars

PROJECT_ROOT = Path(__file__).resolve().parents[4] # apps/backend/src/shoe_recommender/

class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        # Use top level .env file (one level above apps/backend/)
        env_file=PROJECT_ROOT / ".env",
        env_ignore_empty=True,
        extra="ignore",
    )
    
    DATABASE_URL: PostgresDsn
    
    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def _use_psycopg_driver(cls, value: str | PostgresDsn) -> str:
        database_url = str(value)
        for scheme in ("postgres://", "postgresql://"):
            if database_url.startswith(scheme):
                return database_url.replace(scheme, "postgresql+psycopg://", 1)
        return database_url
    
    # database_path: Path = PROJECT_ROOT / "data"/ "shoes.db"


settings = Settings() # type: ignore # ty: ignore[unused-ignore-comment]
