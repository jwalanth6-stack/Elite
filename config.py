from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    PROJECT_NAME: str = "ELITE"
    PROJECT_VERSION: str = "4.0.0"
    API_V1_STR: str = "/api/v1"
    DATABASE_URL: str = "sqlite:///./database/elite.db"
    SECRET_KEY: str = "elite-local-development-secret-change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 30
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
