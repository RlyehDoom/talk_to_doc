"""Pydantic models for API request/response schemas."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class HealthStatus(str, Enum):
    """Health status enumeration."""

    HEALTHY = "healthy"
    UNHEALTHY = "unhealthy"
    DEGRADED = "degraded"


class Species(str, Enum):
    """Animal species enumeration."""

    CANINO = "Canino"
    FELINO = "Felino"
    EQUINO = "Equino"
    BOVINO = "Bovino"
    OTRO = "Otro"


class Sex(str, Enum):
    """Animal sex enumeration."""

    MACHO = "Macho"
    HEMBRA = "Hembra"
    MACHO_CASTRADO = "Macho Castrado"
    HEMBRA_CASTRADA = "Hembra Castrada"


class ReportTypeEnum(str, Enum):
    """Report type enumeration."""

    ECOGRAFIA_ABDOMINAL = "Ecografía Abdominal"
    RADIOGRAFIA = "Radiografía"
    ANALISIS_CLINICO = "Análisis Clínico"


# Request Models


class TranscribeAudioRequest(BaseModel):
    """Request model for audio transcription."""

    language: str = Field(
        default="es",
        description="Language code (ISO 639-1)",
        pattern="^[a-z]{2}$",
    )
    detect_language: bool = Field(
        default=False,
        description="Auto-detect language from audio",
    )


class GenerateReportRequest(BaseModel):
    """Request model for medical report generation."""

    transcription_id: Optional[UUID] = Field(
        default=None,
        description="ID of existing transcription (if available)",
    )
    transcription_text: Optional[str] = Field(
        default=None,
        description="Raw transcription text (if transcription_id not provided)",
        min_length=10,
    )
    patient_name: str = Field(
        ...,
        description="Patient name",
        min_length=1,
        max_length=150,
    )
    species: Species = Field(
        ...,
        description="Animal species",
    )
    breed: str = Field(
        ...,
        description="Animal breed",
        min_length=1,
        max_length=150,
    )
    age: str = Field(
        ...,
        description="Animal age (e.g., '5 años', '2 meses')",
        min_length=1,
        max_length=100,
    )
    sex: Sex = Field(
        ...,
        description="Animal sex",
    )
    owner_name: str = Field(
        ...,
        description="Owner name (supports long compound names)",
        min_length=1,
        max_length=200,
    )
    exam_date: str = Field(
        ...,
        description="Examination date (YYYY-MM-DD)",
        pattern=r"^\d{4}-\d{2}-\d{2}$",
    )
    requesting_doctor: str = Field(
        default="CO",
        description="Requesting doctor name or initials",
        max_length=150,
    )
    clinical_history: str = Field(
        default="General.",
        description="Clinical history summary",
        max_length=2000,
    )
    report_type: ReportTypeEnum = Field(
        default=ReportTypeEnum.ECOGRAFIA_ABDOMINAL,
        description="Type of report to generate",
    )
    sections: Optional[list[dict[str, Any]]] = Field(
        default=None,
        description="Pre-extracted sections with user edits (optional)",
    )
    conclusions: Optional[str] = Field(
        default=None,
        description="Medical conclusions from the exam",
    )

    @field_validator("transcription_id", "transcription_text")
    @classmethod
    def validate_transcription_source(cls, v: Optional[str], info) -> Optional[str]:
        """Ensure at least one transcription source is provided."""
        # This validation will be completed in model_validator
        return v

    @classmethod
    def model_validate(cls, *args, **kwargs):
        """Validate that either transcription_id or transcription_text is provided."""
        instance = super().model_validate(*args, **kwargs)
        if not instance.transcription_id and not instance.transcription_text:
            raise ValueError("Either transcription_id or transcription_text must be provided")
        return instance


# Response Models


class HealthResponse(BaseModel):
    """Health check response."""

    status: HealthStatus = Field(..., description="Overall health status")
    timestamp: datetime = Field(..., description="Check timestamp")
    version: str = Field(..., description="API version")
    services: Dict[str, bool] = Field(
        default_factory=dict,
        description="Status of individual services",
    )


class UploadResponse(BaseModel):
    """File upload response."""

    file_id: UUID = Field(..., description="Unique file identifier")
    filename: str = Field(..., description="Original filename")
    size_bytes: int = Field(..., description="File size in bytes")
    mime_type: str = Field(..., description="MIME type of the file")
    upload_time: datetime = Field(..., description="Upload timestamp")


class AudioMetadataResponse(BaseModel):
    """Audio metadata information."""

    duration_seconds: float = Field(..., description="Audio duration in seconds")
    format: str = Field(..., description="Audio format")
    sample_rate: Optional[int] = Field(None, description="Sample rate in Hz")
    channels: Optional[int] = Field(None, description="Number of audio channels")


class TranscriptionSegment(BaseModel):
    """Transcription segment with timestamp."""

    start: float = Field(..., description="Start time in seconds")
    end: float = Field(..., description="End time in seconds")
    text: str = Field(..., description="Transcribed text")


class TranscriptionResponse(BaseModel):
    """Transcription response."""

    id: UUID = Field(..., description="Transcription ID")
    text: str = Field(..., description="Full transcribed text")
    language: str = Field(..., description="Detected/specified language")
    duration_seconds: float = Field(..., description="Audio duration")
    word_count: int = Field(..., description="Number of words")
    processing_time_seconds: float = Field(..., description="Processing time")
    segments: List[TranscriptionSegment] = Field(
        default_factory=list,
        description="Timestamped segments",
    )
    metadata: AudioMetadataResponse = Field(..., description="Audio metadata")
    patient_metadata: Optional[Dict[str, Any]] = Field(
        default=None,
        description="LLM-extracted patient metadata (patient_name, species, breed, age, sex, owner_name, exam_date, requesting_doctor)",
    )
    created_at: datetime = Field(..., description="Creation timestamp")


class ReportSection(BaseModel):
    """Medical report section."""

    name: str = Field(..., description="Section name")
    content: str = Field(..., description="Section content")
    order: int = Field(..., description="Display order")


class PatientInfoResponse(BaseModel):
    """Patient information."""

    name: str = Field(..., description="Patient name")
    species: str = Field(..., description="Species")
    breed: str = Field(..., description="Breed")
    age: str = Field(..., description="Age")
    sex: str = Field(..., description="Sex")
    owner_name: str = Field(..., description="Owner name")
    exam_date: str = Field(..., description="Examination date")
    requesting_doctor: str = Field(..., description="Requesting doctor")
    clinical_history: str = Field(..., description="Clinical history")


class MedicalReportResponse(BaseModel):
    """Medical report response."""

    id: UUID = Field(..., description="Report ID")
    report_type: str = Field(..., description="Type of report")
    patient_info: PatientInfoResponse = Field(..., description="Patient information")
    sections: List[ReportSection] = Field(..., description="Report sections")
    conclusions: str = Field(default="", description="Medical conclusions")
    is_complete: bool = Field(..., description="Whether report is complete")
    missing_sections: List[str] = Field(
        default_factory=list,
        description="Names of missing sections",
    )
    created_at: datetime = Field(..., description="Creation timestamp")
    markdown: str = Field(..., description="Report in markdown format")


class DownloadResponse(BaseModel):
    """Download response."""

    report_id: UUID = Field(..., description="Report ID")
    filename: str = Field(..., description="Generated filename")
    file_size_bytes: int = Field(..., description="File size")


class ErrorResponse(BaseModel):
    """Error response."""

    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Error message")
    details: Optional[Dict] = Field(None, description="Additional error details")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Error timestamp")


class ListResponse(BaseModel):
    """Generic list response with pagination."""

    items: List[Dict] = Field(..., description="List of items")
    total: int = Field(..., description="Total number of items")
    limit: int = Field(..., description="Items per page")
    offset: int = Field(..., description="Offset from start")
