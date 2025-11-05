"""Whisper-based audio transcription service."""

import time
from datetime import datetime
from pathlib import Path
from typing import Optional

import structlog
import torch
import whisper
from whisper import Whisper
from whisper.tokenizer import LANGUAGES

from ...application.services.audio_transcription_service import AudioTranscriptionService
from ...domain.entities.transcription import Transcription
from ...domain.value_objects.audio_metadata import (
    AudioFormat,
    AudioMetadata,
    TranscriptionSegment,
)
from ...domain.exceptions import ValidationError
from ..config import settings

logger = structlog.get_logger()


class TranscriptionError(Exception):
    """Raised when transcription fails."""

    pass


class WhisperTranscriptionService(AudioTranscriptionService):
    """Audio transcription service using OpenAI Whisper.

    This implementation uses the Whisper model for robust audio transcription
    with support for multiple languages and automatic language detection.

    Attributes:
        model: Loaded Whisper model
        device: Device to run model on (cpu or cuda)
        model_size: Size of Whisper model
    """

    def __init__(
        self,
        model_size: Optional[str] = None,
        device: Optional[str] = None,
    ):
        """Initialize Whisper transcription service.

        Args:
            model_size: Whisper model size (tiny, base, small, medium, large)
            device: Device to run on (cpu or cuda)
        """
        self.model_size = model_size or settings.whisper_model_size
        self.device = device or settings.whisper_device

        # Validate device availability
        if self.device == "cuda" and not torch.cuda.is_available():
            logger.warning(
                "CUDA requested but not available, falling back to CPU",
                requested_device=self.device,
            )
            self.device = "cpu"

        self.model: Optional[Whisper] = None
        self._supported_formats = ["mp3", "wav", "m4a", "flac", "ogg", "mp4", "webm"]

        logger.info(
            "Initialized Whisper service",
            model_size=self.model_size,
            device=self.device,
        )

    def _load_model(self) -> Whisper:
        """Load Whisper model lazily.

        Returns:
            Loaded Whisper model

        Raises:
            TranscriptionError: If model loading fails
        """
        if self.model is not None:
            return self.model

        try:
            logger.info("Loading Whisper model", model_size=self.model_size)
            self.model = whisper.load_model(self.model_size, device=self.device)
            logger.info("Whisper model loaded successfully")
            return self.model
        except Exception as e:
            raise TranscriptionError(f"Failed to load Whisper model: {e}") from e

    async def validate_audio_file(self, audio_path: Path) -> None:
        """Validate audio file before transcription.

        Args:
            audio_path: Path to audio file

        Raises:
            ValidationError: If file is invalid
        """
        # Check file exists
        if not audio_path.exists():
            raise ValidationError(f"Audio file not found: {audio_path}")

        # Check file is readable
        if not audio_path.is_file():
            raise ValidationError(f"Path is not a file: {audio_path}")

        # Check file size
        file_size = audio_path.stat().st_size
        if file_size > settings.max_audio_size_bytes:
            raise ValidationError(
                f"Audio file too large: {file_size / (1024*1024):.2f}MB, "
                f"max: {settings.max_audio_size_mb}MB"
            )

        if file_size == 0:
            raise ValidationError("Audio file is empty")

        # Check format
        try:
            AudioFormat.from_path(audio_path)
        except ValueError as e:
            raise ValidationError(str(e)) from e

    async def transcribe(
        self,
        audio_path: Path,
        language: str = "es",
        detect_language: bool = False,
    ) -> Transcription:
        """Transcribe audio file to text using Whisper.

        Args:
            audio_path: Path to audio file
            language: Target language code (ISO 639-1)
            detect_language: Whether to auto-detect language

        Returns:
            Transcription entity with segments and metadata

        Raises:
            TranscriptionError: If transcription fails
            ValidationError: If audio file is invalid
        """
        log = logger.bind(
            audio_path=str(audio_path),
            language=language,
            detect_language=detect_language,
        )

        log.info("Starting transcription")
        start_time = time.time()

        try:
            # Validate file
            await self.validate_audio_file(audio_path)

            # Load model
            model = self._load_model()

            # Prepare transcription options
            transcribe_options = {
                "verbose": False,
                "word_timestamps": True,
            }

            if not detect_language:
                # Validate language code
                if language not in LANGUAGES:
                    raise ValidationError(
                        f"Unsupported language: {language}. "
                        f"Supported: {', '.join(LANGUAGES.keys())}"
                    )
                transcribe_options["language"] = language

            # Perform transcription
            log.debug("Running Whisper transcription")
            result = model.transcribe(str(audio_path), **transcribe_options)

            processing_time = time.time() - start_time

            # Extract detected language
            detected_language = result.get("language", language)

            # Build transcription segments
            segments = []
            for segment_data in result.get("segments", []):
                segment = TranscriptionSegment(
                    text=segment_data["text"].strip(),
                    start_time=segment_data["start"],
                    end_time=segment_data["end"],
                    confidence=1.0,  # Whisper doesn't provide per-segment confidence
                )
                segments.append(segment)

            # Get audio metadata
            audio_metadata = AudioMetadata(
                file_path=audio_path,
                format=AudioFormat.from_path(audio_path),
                duration_seconds=result.get("duration", 0.0),
                sample_rate=16000,  # Whisper uses 16kHz internally
                file_size_bytes=audio_path.stat().st_size,
                created_at=datetime.fromtimestamp(audio_path.stat().st_ctime),
                language=detected_language,
            )

            # Create transcription entity
            transcription = Transcription(
                audio_metadata=audio_metadata,
                full_text=result["text"].strip(),
                segments=segments,
                language=detected_language,
                processing_time_seconds=processing_time,
                model_version=f"whisper-{self.model_size}",
            )

            log.info(
                "Transcription completed successfully",
                transcription_id=str(transcription.id),
                word_count=transcription.word_count,
                segments_count=len(segments),
                detected_language=detected_language,
                processing_time=processing_time,
            )

            return transcription

        except ValidationError:
            raise
        except Exception as e:
            processing_time = time.time() - start_time
            log.error(
                "Transcription failed",
                error=str(e),
                error_type=type(e).__name__,
                processing_time=processing_time,
            )
            raise TranscriptionError(f"Transcription failed: {e}") from e

    def get_supported_formats(self) -> list[str]:
        """Get list of supported audio formats.

        Returns:
            List of supported file extensions
        """
        return self._supported_formats.copy()
