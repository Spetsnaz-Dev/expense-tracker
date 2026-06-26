from pydantic_settings import BaseSettings
from typing import List
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Settings(BaseSettings):
    """
    Application settings loaded from .env file
    """
    
    # Database Configuration
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./expense_service.db")
    db_echo: bool = os.getenv("DB_ECHO", "False").lower() == "true"
    
    # API Configuration
    api_host: str = os.getenv("API_HOST", "0.0.0.0")
    api_port: int = int(os.getenv("API_PORT", "8000"))
    api_title: str = os.getenv("API_TITLE", "Expense Service API")
    api_version: str = os.getenv("API_VERSION", "1.0.0")
    
    # Environment
    environment: str = os.getenv("ENVIRONMENT", "development")
    
    # CORS Configuration
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    def __init__(self, **data):
        super().__init__(**data)
        # Parse CORS_ORIGINS from environment if it exists
        cors_env = os.getenv("CORS_ORIGINS")
        if cors_env:
            import json
            try:
                self.cors_origins = json.loads(cors_env)
            except:
                pass
    
    @property
    def is_development(self) -> bool:
        """Check if running in development mode"""
        return self.environment.lower() == "development"
    
    @property
    def is_production(self) -> bool:
        """Check if running in production mode"""
        return self.environment.lower() == "production"


# Create global settings instance
settings = Settings()
