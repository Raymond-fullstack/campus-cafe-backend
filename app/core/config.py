from pydantic_settings import BaseSettings, SettingsConfigDict
import pymysql


class Settings(BaseSettings):
    # DATABASE_URL: str = "mysql+pymysql://root:@localhost:3306/cafeteria_db"
    DATABASE_URL="mysql+pymysql://sql3825534:Y91msS7r8M@sql3.freesqldatabase.com/sql3825534"
    JWT_SECRET: str = "HbuwNvOKdfTbxrOuOvShUhCiMpX3pGGMFE9qTFDouzR9FcQaazSGxaPxetmnI5xxVgGvszJEa2Ua0x6aKSA3cg"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    DEFAULT_STAFF_PASSWORD: str = "cafe123"
    CORS_ORIGINS: str = "http://localhost:5173"

    # Use .env for local development. In Render, actual environment variables
    # are injected via the dashboard or render.yaml envVars/secrets.
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def cors_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


settings = Settings()
