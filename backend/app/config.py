from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    # Database - Using SQLite for testing
    DATABASE_URL: str = "sqlite:///./rental_website.db"
    
    # API
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Rental Website API"
    VERSION: str = "1.0.0"
    DESCRIPTION: str = "API para sistema de locação de apartamentos"
    
    # Security
    SECRET_KEY: str = "rental-website-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    
    # CORS - Frontend URLs
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",  # React dev server
        "http://localhost:5173",  # Vite dev server
        "https://localhost:3000",
        "https://localhost:5173"
    ]
    
    # File Upload Configuration
    MAX_UPLOAD_SIZE: int = 50 * 1024 * 1024  # 50MB
    UPLOAD_PATH: str = "app/static/uploads"
    ALLOWED_IMAGE_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".gif", ".webp"]
    ALLOWED_VIDEO_EXTENSIONS: List[str] = [".mp4", ".webm", ".mov", ".avi"]
    ALLOWED_DOCUMENT_EXTENSIONS: List[str] = [".pdf", ".doc", ".docx", ".txt"]
    
    # Brazilian specific settings
    TIMEZONE: str = "America/Sao_Paulo"
    CURRENCY: str = "BRL"
    
    # External APIs
    VIACEP_API_URL: str = "https://viacep.com.br/ws"
    
    # Email Configuration (for future use)
    SMTP_SERVER: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    
    # Environment
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Global settings instance
settings = Settings()