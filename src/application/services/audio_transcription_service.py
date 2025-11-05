"""Audio transcription service interface."""

from abc import ABC, abstractmethod
from pathlib import Path

from ...domain.entities.transcription import Transcription


class AudioTranscriptionService(ABC):
    """Service interface for audio transcription.

    This follows the Strategy pattern to allow different
    transcription implementations (Whisper, Cloud APIs, etc.)
    """

    @abstractmethod
    async def transcribe(
        self, audio_path: Path, language: str = "es", detect_language: bool = False
    ) -> Transcription:
        """Transcribe audio file to text.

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
        pass

    @abstractmethod
    async def validate_audio_file(self, audio_path: Path) -> None:
        """Validate audio file before transcription.

        Args:
            audio_path: Path to audio file

        Raises:
            ValidationError: If file is invalid
        """
        pass

    @abstractmethod
    def get_supported_formats(self) -> list[str]:
        """Get list of supported audio formats.

        Returns:
            List of supported file extensions
        """
        pass
