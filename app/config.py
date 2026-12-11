from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite+aiosqlite:///./invoicepilot.db"
    env: str = "development"
    log_level: str = "INFO"

    odoo_url: str = "http://localhost:8069"
    odoo_database: str = "odoo17"
    odoo_username: str = "admin"
    odoo_password: str = "admin"
    odoo_timeout: float = 10.0
