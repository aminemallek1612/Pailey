"""Application settings and configuration."""

import os
from typing import Optional
from pydantic import BaseSettings, validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database
    database_url: str
    
    # Stripe
    stripe_api_key: str
    stripe_webhook_secret: str
    
    # API
    api_base_url: str = "http://localhost:8000"
    secret_key: str
    
    # Environment
    environment: str = "development"
    debug: bool = True
    
    # CORS
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    @validator("database_url")
    def validate_database_url(cls, v):
        """Validate database URL format."""
        if not v.startswith(("postgresql://", "postgres://")):
            raise ValueError("Database URL must be a PostgreSQL connection string")
        return v
    
    @validator("stripe_api_key")
    def validate_stripe_key(cls, v):
        """Validate Stripe API key format."""
        if not v.startswith(("sk_test_", "sk_live_")):
            raise ValueError("Stripe API key must start with sk_test_ or sk_live_")
        return v
    
    @validator("stripe_webhook_secret")
    def validate_webhook_secret(cls, v):
        """Validate Stripe webhook secret format."""
        if not v.startswith("whsec_"):
            raise ValueError("Stripe webhook secret must start with whsec_")
        return v
    
    class Config:
        """Pydantic config."""
        env_file = ".env"
        case_sensitive = False


# Global settings instance
settings = Settings()

