"""Transcribe audio use case."""

import structlog
from pathlib import Path
from typing import Optional

from ...domain.entities.transcription import Transcription
from ...domain.repositories.transcription_repository import TranscriptionRepository
from ..services.audio_transcription_service import AudioTranscriptionService

logger = structlog.get_logger()


class TranscribeAudioUseCase:
    """Use case for transcribing audio files.

    This encapsulates the business logic for audio transcription,
    including validation, processing, and persistence.

    Attributes:
        transcription_service: Service for performing transcription
        transcription_repository: Repository for storing results
    """

    def __init__(
        self,
        transcription_service: AudioTranscriptionService,
        transcription_repository: TranscriptionRepository,
    ):
        """Initialize use case with dependencies.

        Args:
            transcription_service: Transcription service implementation
            transcription_repository: Repository implementation
        """
        self.transcription_service = transcription_service
        self.transcription_repository = transcription_repository

    async def execute(
        self,
        audio_path: Path,
        language: str = "es",
        detect_language: bool = False,
        save_result: bool = True,
    ) -> Transcription:
        """Execute audio transcription use case.

        Args:
            audio_path: Path to audio file
            language: Target language (default: Spanish)
            detect_language: Auto-detect language
            save_result: Whether to persist transcription

        Returns:
            Transcription entity

        Raises:
            ValidationError: If audio file is invalid
            TranscriptionError: If transcription fails
            RepositoryError: If persistence fails
        """
        log = logger.bind(
            use_case="transcribe_audio",
            audio_path=str(audio_path),
            language=language,
            detect_language=detect_language,
        )

        log.info("Starting audio transcription")

        # Validate audio file
        await self.transcription_service.validate_audio_file(audio_path)
        log.debug("Audio file validated")

        # Check if transcription already exists
        existing_transcription = await self.transcription_repository.find_by_audio_path(
            audio_path
        )
        if existing_transcription:
            log.info(
                "Found existing transcription",
                transcription_id=str(existing_transcription.id),
            )
            return existing_transcription

        # Perform transcription
        transcription = await self.transcription_service.transcribe(
            audio_path=audio_path,
            language=language,
            detect_language=detect_language,
        )

        log.info(
            "Transcription completed",
            transcription_id=str(transcription.id),
            word_count=transcription.word_count,
            duration_seconds=transcription.duration_seconds,
            processing_time=transcription.processing_time_seconds,
        )

        # Save if requested
        if save_result:
            await self.transcription_repository.save(transcription)
            log.debug("Transcription saved to repository")

        return transcription
