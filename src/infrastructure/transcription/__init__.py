"""Transcription service implementations."""

from .deepgram_service import DeepgramTranscriptionService

# Optional Whisper import (only if dependencies are installed)
try:
    from .whisper_service import WhisperTranscriptionService
    __all__ = ["WhisperTranscriptionService", "DeepgramTranscriptionService"]
except ImportError:
    WhisperTranscriptionService = None
    __all__ = ["DeepgramTranscriptionService"]
