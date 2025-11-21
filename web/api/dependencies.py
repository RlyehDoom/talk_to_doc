"""Dependency injection for FastAPI routes - UPDATED VERSION.

This module sets up the dependency injection container for the API,
integrating with the existing application services and use cases.

IMPORTANT: This is an updated version that properly initializes the report repository.
Replace web/api/dependencies.py with this file.
"""

import structlog
from pathlib import Path
from typing import AsyncGenerator

from fastapi import Depends

from src.application.services.audio_transcription_service import AudioTranscriptionService
from src.application.services.report_generation_service import ReportGenerationService
from src.application.use_cases.export_report_to_docx import ExportReportToDocxUseCase
from src.application.use_cases.generate_medical_report import GenerateMedicalReportUseCase
from src.application.use_cases.transcribe_audio import TranscribeAudioUseCase
from src.infrastructure.config import settings
from src.infrastructure.logging_config import configure_logging
from src.infrastructure.repositories.in_memory_report_repository import (
    InMemoryReportRepository,
)
from src.infrastructure.repositories.in_memory_transcription_repository import (
    InMemoryTranscriptionRepository,
)
from src.infrastructure.transcription.deepgram_service import DeepgramTranscriptionService

# Optional Whisper import (only if dependencies are installed)
try:
    from src.infrastructure.transcription.whisper_service import WhisperTranscriptionService
    WHISPER_AVAILABLE = True
except ImportError as e:
    WhisperTranscriptionService = None
    WHISPER_AVAILABLE = False
    _whisper_import_error = str(e)

logger = structlog.get_logger()


# Repository instances (singleton-like behavior)
_transcription_repository = None
_report_repository = None
_whisper_service = None
_deepgram_service = None


def get_transcription_repository() -> InMemoryTranscriptionRepository:
    """Get transcription repository instance.

    Returns:
        Singleton instance of transcription repository
    """
    global _transcription_repository
    if _transcription_repository is None:
        _transcription_repository = InMemoryTranscriptionRepository()
        logger.info("Initialized transcription repository")
    return _transcription_repository


def get_report_repository() -> InMemoryReportRepository:
    """Get report repository instance.

    Returns:
        Singleton instance of report repository
    """
    global _report_repository
    if _report_repository is None:
        _report_repository = InMemoryReportRepository()
        logger.info("Initialized report repository")
    return _report_repository


async def get_whisper_service() -> WhisperTranscriptionService:
    """Get Whisper transcription service instance.

    Returns:
        Singleton instance of Whisper service

    Raises:
        RuntimeError: If Whisper dependencies are not installed
    """
    if not WHISPER_AVAILABLE:
        error_msg = (
            "Whisper transcription service is not available. "
            "The required dependencies (torch, torchaudio, openai-whisper) are not installed. "
            f"Import error: {_whisper_import_error}. "
            "To use Whisper, install with: pip install -e '.[whisper]' or use TRANSCRIPTION_SERVICE=deepgram"
        )
        logger.error(error_msg)
        raise RuntimeError(error_msg)

    global _whisper_service
    if _whisper_service is None:
        _whisper_service = WhisperTranscriptionService(
            model_size=settings.whisper_model_size,
            device=settings.whisper_device,
        )
        logger.info(
            "Initialized Whisper service",
            model_size=settings.whisper_model_size,
            device=settings.whisper_device,
        )
    return _whisper_service


async def get_deepgram_service() -> DeepgramTranscriptionService:
    """Get Deepgram transcription service instance.

    Returns:
        Singleton instance of Deepgram service
    """
    global _deepgram_service
    if _deepgram_service is None:
        _deepgram_service = DeepgramTranscriptionService(
            api_key=settings.deepgram_api_key,
            language=settings.deepgram_language,
        )
        logger.info(
            "Initialized Deepgram service",
            language=settings.deepgram_language,
        )
    return _deepgram_service


async def get_transcription_service() -> AudioTranscriptionService:
    """Get audio transcription service based on configuration.

    Returns:
        Audio transcription service instance (Whisper or Deepgram)

    Raises:
        RuntimeError: If requested service is not available
    """
    service_type = settings.transcription_service.lower()

    if service_type == "deepgram":
        logger.info("Using Deepgram transcription service")
        return await get_deepgram_service()
    elif service_type == "whisper":
        if not WHISPER_AVAILABLE:
            logger.warning(
                "Whisper service requested but not available, falling back to Deepgram. "
                "To use Whisper, install dependencies with: pip install -e '.[whisper]'"
            )
            return await get_deepgram_service()
        logger.info("Using Whisper transcription service")
        return await get_whisper_service()
    else:
        logger.warning(
            f"Unknown transcription service '{service_type}', defaulting to Deepgram"
        )
        return await get_deepgram_service()


async def get_report_generation_service() -> ReportGenerationService:
    """Get report generation service.

    This creates a mock service for demo purposes.
    In production, you would use an LLM-based service.

    Returns:
        Report generation service instance
    """
    # Import here to avoid circular imports
    from src.domain.entities.medical_report import MedicalReport
    from src.domain.entities.transcription import Transcription
    from src.domain.value_objects.patient_info import PatientInfo
    from src.domain.value_objects.report_section import ReportSection

    class MockReportGenerationService(ReportGenerationService):
        """Mock service for generating reports from transcriptions."""

        async def generate_from_transcription(
            self,
            transcription: Transcription,
            patient_info: PatientInfo,
            report_type,
        ) -> MedicalReport:
            """Generate a medical report from transcription."""
            # For demo purposes, extract sections from the transcription
            # In production, this would use an LLM to intelligently extract information

            text = transcription.full_text.lower()
            sections = []

            # Define sections for ecography report
            section_keywords = {
                "Vejiga": ["vejiga", "bladder"],
                "Uretra": ["uretra", "urethra"],
                "Reproductivo": ["útero", "ovarios", "testículos", "próstata"],
                "Bazo": ["bazo", "spleen"],
                "Riñón izquierdo": ["riñón izquierdo", "left kidney"],
                "Riñón derecho": ["riñón derecho", "right kidney"],
                "Estómago": ["estómago", "stomach"],
                "Duodeno": ["duodeno", "duodenum"],
                "Yeyuno": ["yeyuno", "jejunum"],
                "Íleon": ["íleon", "ileum"],
                "Colon": ["colon"],
                "Hígado": ["hígado", "liver"],
                "Vesícula biliar": ["vesícula", "gallbladder"],
                "Linfonodos": ["linfonodos", "lymph"],
                "Páncreas": ["páncreas", "pancreas"],
                "Adrenal izquierda": ["adrenal izquierda", "left adrenal"],
                "Adrenal derecha": ["adrenal derecha", "right adrenal"],
                "Cavidad peritoneal": ["cavidad peritoneal", "peritoneal"],
                "Otros": ["otros", "other"],
                "Imagen diafragmática": ["diafragma", "diaphragm"],
            }

            # Extract sections based on keywords
            for idx, (section_name, keywords) in enumerate(section_keywords.items()):
                content = "Sin alteraciones evidentes."

                # Check if any keyword is mentioned
                for keyword in keywords:
                    if keyword in text:
                        # Extract sentence containing the keyword
                        sentences = transcription.full_text.split(".")
                        for sentence in sentences:
                            if keyword.lower() in sentence.lower():
                                content = sentence.strip() + "."
                                break
                        break

                sections.append(
                    ReportSection(
                        name=section_name, content=content, order=idx + 1
                    )
                )

            # Extract conclusions
            conclusions = []
            if "conclusión" in text or "conclusion" in text:
                # Try to extract conclusion
                conclusions.append(
                    "Se observan hallazgos descritos en el informe. "
                    "Se recomienda seguimiento según criterio médico."
                )

            # Create report
            report = MedicalReport(
                report_type=report_type,
                patient_info=patient_info,
                sections={s.name: s for s in sections},
                conclusions=conclusions,
            )

            return report

        async def fill_report_template(
            self, template_path, patient_info: PatientInfo, sections_data: dict[str, str]
        ) -> MedicalReport:
            """Fill a report template with data (mock implementation)."""
            # Mock implementation - not used in current workflow
            from src.domain.entities.medical_report import MedicalReport, ReportType
            from src.domain.value_objects.report_section import ReportSection

            sections = [
                ReportSection(name=name, content=content, order=idx + 1)
                for idx, (name, content) in enumerate(sections_data.items())
            ]

            return MedicalReport(
                report_type=ReportType.ECOGRAFIA_ABDOMINAL,
                patient_info=patient_info,
                sections={s.name: s for s in sections},
                conclusions=[],
            )

        async def extract_structured_data(self, transcription_text: str) -> dict[str, str]:
            """Extract structured data from transcription text (mock implementation)."""
            # Mock implementation - returns simple extraction
            return {
                "summary": transcription_text[:200] + "..." if len(transcription_text) > 200 else transcription_text
            }

    return MockReportGenerationService()


# Use Case Dependencies


async def get_transcribe_audio_use_case(
    transcription_service: AudioTranscriptionService = Depends(get_transcription_service),
    transcription_repository: InMemoryTranscriptionRepository = Depends(
        get_transcription_repository
    ),
) -> TranscribeAudioUseCase:
    """Get transcribe audio use case.

    Args:
        transcription_service: Transcription service dependency
        transcription_repository: Repository dependency

    Returns:
        Configured use case instance
    """
    return TranscribeAudioUseCase(
        transcription_service=transcription_service,
        transcription_repository=transcription_repository,
    )


async def get_generate_report_use_case(
    report_service: ReportGenerationService = Depends(get_report_generation_service),
    report_repository: InMemoryReportRepository = Depends(get_report_repository),
    transcription_repository: InMemoryTranscriptionRepository = Depends(
        get_transcription_repository
    ),
) -> GenerateMedicalReportUseCase:
    """Get generate medical report use case.

    Args:
        report_service: Report generation service dependency
        report_repository: Report repository dependency
        transcription_repository: Transcription repository dependency

    Returns:
        Configured use case instance
    """
    return GenerateMedicalReportUseCase(
        report_service=report_service,
        report_repository=report_repository,
        transcription_repository=transcription_repository,
    )


async def get_export_report_use_case(
    report_repository: InMemoryReportRepository = Depends(get_report_repository),
) -> ExportReportToDocxUseCase:
    """Get export report to DOCX use case.

    Args:
        report_repository: Report repository dependency

    Returns:
        Configured use case instance
    """
    return ExportReportToDocxUseCase(
        report_repository=report_repository,
    )


def initialize_logging() -> None:
    """Initialize application logging.

    This should be called once at application startup.
    """
    configure_logging()
    logger.info(
        "Logging initialized",
        log_level=settings.log_level,
        log_format=settings.log_format,
    )

    # Log transcription service availability
    if WHISPER_AVAILABLE:
        logger.info("Whisper transcription service is available")
    else:
        logger.warning(
            "Whisper transcription service is NOT available - only Deepgram can be used. "
            "To enable Whisper, install dependencies with: pip install -e '.[whisper]'"
        )
