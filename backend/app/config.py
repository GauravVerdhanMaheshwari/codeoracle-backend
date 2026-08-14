from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "CodeOracle"
    # Fallback to local Postgres URL if environment variable is not provided
    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/codeoracle"

    class Config:
        env_file = ".env"

settings = Settings()