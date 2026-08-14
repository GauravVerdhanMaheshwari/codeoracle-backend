import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "CodeOracle"
    # Fallback to local postgres if DATABASE_URL isn't in env
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://postgres:postgres@db:5432/codeoracle"
    )

    class Config:
        case_sensitive = True

settings = Settings()