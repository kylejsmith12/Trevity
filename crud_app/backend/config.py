"""
Configuration settings for the application
Loads environment variables and provides settings class
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Database settings - uses trevity schema
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/Trevity_Crud"
    DATABASE_SCHEMA: str = "trevity"  # Schema name
    
    # API settings
    API_HOST: str = "127.0.0.1"
    API_PORT: int = 8001
    API_TITLE: str = "CRUD API"
    API_VERSION: str = "1.0.0"
    
    # CORS settings - allows frontend to communicate with backend
    CORS_ORIGINS: list = ["*"]  # In production, specify exact origins
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Create and cache settings instance
    lru_cache ensures we only create one instance
    """
    return Settings()


# Create a global settings instance
settings = get_settings()