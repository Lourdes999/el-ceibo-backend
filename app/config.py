"""Configuración: se lee del archivo .env (como application.properties en Spring)."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "el_ceibo_db"
    db_username: str = "postgres"
    db_password: str = ""

    # Direcciones del frontend que pueden llamar a la API (CORS)
    cors_origins: list[str] = ["http://localhost:4200"]


settings = Settings()
