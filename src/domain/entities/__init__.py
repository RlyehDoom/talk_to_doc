"""Domain entities."""

from .medical_report import MedicalReport, ReportType
from .transcription import Transcription

__all__ = [
    "MedicalReport",
    "ReportType",
    "Transcription",
]
