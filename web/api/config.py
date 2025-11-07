"""Web API configuration."""

from pathlib import Path
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class APISettings(BaseSettings):
    """Configuration for the web API.

    This extends the core application settings with web-specific
    configuration like CORS, file uploads, and API keys.

    Attributes:
        api_title: API title for documentation
        api_version: API version
        api_prefix: URL prefix for all API routes
        upload_dir: Directory for temporary file uploads
        max_upload_size_mb: Maximum upload file size in MB
        allowed_audio_extensions: List of allowed audio file extensions
        cors_origins: Allowed CORS origins
        cors_allow_credentials: Allow credentials in CORS
        enable_docs: Enable API documentation
        workers: Number of Uvicorn workers
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        env_prefix="API_",
    )

    # API Configuration
    api_title: str = Field(
        default="Talk to Doc API",
        description="API title for documentation",
    )
    api_version: str = Field(
        default="1.0.0",
        description="API version",
    )
    api_prefix: str = Field(
        default="/api",
        description="URL prefix for all API routes",
    )
    api_host: str = Field(
        default="0.0.0.0",
        description="Host to bind the API server",
    )
    api_port: int = Field(
        default=8080,
        description="Port to bind the API server",
        gt=0,
        lt=65536,
    )

    # File Upload Configuration
    upload_dir: Path = Field(
        default=Path("/app/data/uploads"),
        description="Directory for temporary file uploads",
    )
    max_upload_size_mb: int = Field(
        default=100,
        description="Maximum upload file size in MB",
        gt=0,
    )
    allowed_audio_extensions: str = Field(
        default=".mp3,.wav,.m4a,.flac,.ogg,.webm",
        description="Comma-separated list of allowed audio extensions",
    )

    # CORS Configuration
    cors_origins: str = Field(
        default="http://localhost:3000,http://localhost:5173,http://localhost:8080",
        description="Comma-separated list of allowed CORS origins",
    )
    cors_allow_credentials: bool = Field(
        default=True,
        description="Allow credentials in CORS requests",
    )
    cors_allow_methods: str = Field(
        default="GET,POST,PUT,DELETE,OPTIONS",
        description="Allowed HTTP methods for CORS",
    )
    cors_allow_headers: str = Field(
        default="*",
        description="Allowed headers for CORS",
    )

    # Documentation
    enable_docs: bool = Field(
        default=True,
        description="Enable API documentation endpoints",
    )

    # Performance
    workers: int = Field(
        default=1,
        description="Number of Uvicorn workers",
        gt=0,
    )
    worker_class: str = Field(
        default="uvicorn.workers.UvicornWorker",
        description="Worker class for Gunicorn",
    )

    # Frontend Static Files
    frontend_dir: Path = Field(
        default=Path("/app/web/frontend/dist"),
        description="Directory containing built frontend static files",
    )

    # Reverse Proxy Configuration (for production deployment behind Nginx)
    root_path: str = Field(
        default="",
        description="Root path for the application (e.g., '/talk-to-doc' for reverse proxy)",
    )

    @field_validator("upload_dir")
    @classmethod
    def ensure_upload_dir_exists(cls, v: Path) -> Path:
        """Ensure upload directory exists."""
        v.mkdir(parents=True, exist_ok=True)
        return v

    @field_validator("frontend_dir")
    @classmethod
    def validate_frontend_dir(cls, v: Path) -> Path:
        """Validate frontend directory (don't create it)."""
        # Don't auto-create frontend_dir - it should exist from build
        # If it doesn't exist, the frontend wasn't built properly
        return v

    @property
    def max_upload_size_bytes(self) -> int:
        """Get max upload size in bytes."""
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def allowed_extensions_list(self) -> List[str]:
        """Get allowed extensions as list."""
        return [ext.strip() for ext in self.allowed_audio_extensions.split(",")]

    @property
    def cors_origins_list(self) -> List[str]:
        """Get CORS origins as list."""
        return [origin.strip() for origin in self.cors_origins.split(",")]

    @property
    def cors_methods_list(self) -> List[str]:
        """Get CORS methods as list."""
        return [method.strip() for method in self.cors_allow_methods.split(",")]


# Global API settings instance
api_settings = APISettings()
