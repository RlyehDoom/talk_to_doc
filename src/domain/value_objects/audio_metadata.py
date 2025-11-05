"""Audio metadata value objects."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional


class AudioFormat(str, Enum):
    """Supported audio formats."""

    MP3 = "mp3"
    WAV = "wav"
    M4A = "m4a"
    FLAC = "flac"
    OGG = "ogg"

    @classmethod
    def from_path(cls, path: Path) -> "AudioFormat":
        """Extract format from file path.

        Args:
            path: Path to audio file

        Returns:
            AudioFormat enum value

        Raises:
            ValueError: If format is not supported
        """
        suffix = path.suffix.lower().lstrip(".")
        try:
            return cls(suffix)
        except ValueError:
            raise ValueError(
                f"Unsupported audio format: {suffix}. "
                f"Supported formats: {', '.join([f.value for f in cls])}"
            )


@dataclass(frozen=True)
class TranscriptionSegment:
    """A segment of transcribed audio with timing information.

    Attributes:
        text: Transcribed text content
        start_time: Start time in seconds
        end_time: End time in seconds
        confidence: Confidence score (0.0 to 1.0)
        speaker_id: Optional speaker identifier for multi-speaker audio
    """

    text: str
    start_time: float
    end_time: float
    confidence: float = 1.0
    speaker_id: Optional[str] = None

    def __post_init__(self) -> None:
        """Validate segment data."""
        if self.start_time < 0:
            raise ValueError("start_time must be non-negative")
        if self.end_time <= self.start_time:
            raise ValueError("end_time must be greater than start_time")
        if not 0.0 <= self.confidence <= 1.0:
            raise ValueError("confidence must be between 0.0 and 1.0")

    @property
    def duration(self) -> float:
        """Get segment duration in seconds."""
        return self.end_time - self.start_time


@dataclass(frozen=True)
class AudioMetadata:
    """Metadata for audio files.

    Attributes:
        file_path: Path to the audio file
        format: Audio format
        duration_seconds: Duration in seconds
        sample_rate: Sample rate in Hz
        file_size_bytes: File size in bytes
        created_at: File creation timestamp
        language: Detected or specified language code
    """

    file_path: Path
    format: AudioFormat
    duration_seconds: float
    sample_rate: int
    file_size_bytes: int
    created_at: datetime
    language: str = "es"

    def __post_init__(self) -> None:
        """Validate metadata."""
        if self.duration_seconds < 0:
            raise ValueError("duration_seconds must be non-negative")
        if self.sample_rate <= 0:
            raise ValueError("sample_rate must be positive")
        if self.file_size_bytes < 0:
            raise ValueError("file_size_bytes must be non-negative")

    @property
    def file_size_mb(self) -> float:
        """Get file size in megabytes."""
        return self.file_size_bytes / (1024 * 1024)
