"""Configuration management."""

from pathlib import Path
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables.

    This uses pydantic-settings for robust configuration management
    with validation and type conversion.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # MCP Server Configuration
    mcp_server_name: str = Field(
        default="medical-transcription-server",
        description="Name of the MCP server",
    )
    mcp_server_version: str = Field(
        default="1.0.0",
        description="Version of the MCP server",
    )

    # Transcription Service Selection
    transcription_service: str = Field(
        default="deepgram",
        description="Transcription service to use (whisper or deepgram)",
    )

    # Whisper Configuration
    whisper_model_size: str = Field(
        default="medium",
        description="Whisper model size (tiny, base, small, medium, large). "
                    "For medical/veterinary transcriptions, use 'medium' or 'large' for best quality.",
    )
    whisper_device: str = Field(
        default="cpu",
        description="Device to run Whisper on (cpu or cuda)",
    )
    whisper_language: str = Field(
        default="es",
        description="Default language for transcription (ISO 639-1 code)",
    )

    # Deepgram Configuration
    deepgram_api_key: Optional[str] = Field(
        default=None,
        description="Deepgram API key for cloud transcription",
    )
    deepgram_language: str = Field(
        default="es",
        description="Default language for Deepgram transcription (ISO 639-1 code)",
    )

    # Audio Processing
    max_audio_size_mb: int = Field(
        default=100,
        description="Maximum audio file size in MB",
        gt=0,
    )
    supported_audio_formats: str = Field(
        default="mp3,wav,m4a,flac,ogg",
        description="Comma-separated list of supported audio formats",
    )

    # Document Processing
    template_dir: Path = Field(
        default=Path("./templates"),
        description="Directory containing report templates",
    )
    output_dir: Path = Field(
        default=Path("./output"),
        description="Directory for output files",
    )

    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)",
    )
    log_format: str = Field(
        default="json",
        description="Log format (json or console)",
    )

    # Performance
    enable_gpu: bool = Field(
        default=False,
        description="Enable GPU acceleration if available",
    )
    transcription_timeout: int = Field(
        default=300,
        description="Transcription timeout in seconds",
        gt=0,
    )
    max_concurrent_transcriptions: int = Field(
        default=2,
        description="Maximum number of concurrent transcriptions",
        gt=0,
    )

    # Ollama Configuration
    use_internal_ollama: bool = Field(
        default=False,
        description="Use Ollama inside Docker container (true) or external Ollama on host (false)",
    )

    # LLM Post-Processing
    enable_llm_postprocessing: bool = Field(
        default=False,
        description="Enable LLM-based intelligent post-processing of transcriptions",
    )
    llm_model: str = Field(
        default="llama3.2:1b",
        description="Ollama model name for post-processing (e.g., llama3.2:1b, phi3:mini)",
    )
    llm_ollama_url: str = Field(
        default="http://host.docker.internal:11434",
        description="Ollama API URL (use host.docker.internal for Windows/Mac, localhost for Linux)",
    )
    llm_timeout: float = Field(
        default=30.0,
        description="LLM request timeout in seconds",
        gt=0,
    )

    # LLM Metadata Extraction
    enable_llm_metadata_extraction: bool = Field(
        default=True,
        description="Enable LLM-based metadata extraction from transcriptions",
    )
    llm_metadata_model: str = Field(
        default="gemma2",
        description="Ollama model name for metadata extraction (e.g., gemma2, llama3.2:3b)",
    )
    llm_metadata_ollama_url: str = Field(
        default="http://host.docker.internal:11434",
        description="Ollama API URL for metadata extraction (use host.docker.internal for Windows/Mac, localhost for Linux)",
    )
    llm_metadata_timeout: float = Field(
        default=60.0,
        description="Metadata extraction request timeout in seconds",
        gt=0,
    )

    @field_validator("transcription_service")
    @classmethod
    def validate_transcription_service(cls, v: str) -> str:
        """Validate transcription service."""
        valid_services = ["whisper", "deepgram"]
        v_lower = v.lower()
        if v_lower not in valid_services:
            raise ValueError(f"transcription_service must be one of {valid_services}")
        return v_lower

    @field_validator("whisper_model_size")
    @classmethod
    def validate_whisper_model_size(cls, v: str) -> str:
        """Validate Whisper model size."""
        valid_sizes = ["tiny", "base", "small", "medium", "large"]
        if v not in valid_sizes:
            raise ValueError(f"whisper_model_size must be one of {valid_sizes}")
        return v

    @field_validator("whisper_device")
    @classmethod
    def validate_whisper_device(cls, v: str) -> str:
        """Validate Whisper device."""
        valid_devices = ["cpu", "cuda"]
        if v not in valid_devices:
            raise ValueError(f"whisper_device must be one of {valid_devices}")
        return v

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level."""
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        v_upper = v.upper()
        if v_upper not in valid_levels:
            raise ValueError(f"log_level must be one of {valid_levels}")
        return v_upper

    @field_validator("log_format")
    @classmethod
    def validate_log_format(cls, v: str) -> str:
        """Validate log format."""
        valid_formats = ["json", "console"]
        if v not in valid_formats:
            raise ValueError(f"log_format must be one of {valid_formats}")
        return v

    @property
    def supported_audio_formats_list(self) -> list[str]:
        """Get supported audio formats as list."""
        return [fmt.strip() for fmt in self.supported_audio_formats.split(",")]

    @property
    def max_audio_size_bytes(self) -> int:
        """Get max audio size in bytes."""
        return self.max_audio_size_mb * 1024 * 1024

    def ensure_directories(self) -> None:
        """Ensure required directories exist."""
        self.template_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
