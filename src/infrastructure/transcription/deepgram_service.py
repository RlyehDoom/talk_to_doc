"""Deepgram-based audio transcription service."""

import time
from datetime import datetime
from pathlib import Path
from typing import Optional
import structlog

from deepgram import DeepgramClient

from ...application.services.audio_transcription_service import AudioTranscriptionService
from ...domain.entities.transcription import Transcription
from ...domain.value_objects.audio_metadata import (
    AudioFormat,
    AudioMetadata,
    TranscriptionSegment,
)
from ...domain.exceptions import ValidationError
from ..config import settings
from .transcription_postprocessor import TranscriptionPostProcessor
from .llm_postprocessor import LLMPostProcessor
from .llm_metadata_extractor import LLMMetadataExtractor

logger = structlog.get_logger()


class TranscriptionError(Exception):
    """Raised when transcription fails."""
    pass


class DeepgramTranscriptionService(AudioTranscriptionService):
    """Audio transcription service using Deepgram API.

    This implementation uses Deepgram's cloud API for fast and accurate
    audio transcription with support for multiple languages.

    Attributes:
        api_key: Deepgram API key
        language: Target language code
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        language: Optional[str] = None,
    ):
        """Initialize Deepgram transcription service.

        Args:
            api_key: Deepgram API key
            language: Target language code (default: es)
        """
        self.api_key = api_key or settings.deepgram_api_key
        self.language = language or settings.deepgram_language

        if not self.api_key:
            raise ValueError("Deepgram API key is required")

        # Initialize Deepgram client with API key
        self._client = DeepgramClient(api_key=self.api_key)
        self._supported_formats = [
            "mp3", "wav", "m4a", "flac", "ogg", "opus",
            "webm", "mp4", "aac", "wma"
        ]
        self._postprocessor = TranscriptionPostProcessor()
        self._llm_postprocessor = LLMPostProcessor(
            enabled=settings.enable_llm_postprocessing,
            model=settings.llm_model,
            ollama_url=settings.llm_ollama_url,
            timeout=settings.llm_timeout,
        )
        self._metadata_extractor = LLMMetadataExtractor(
            enabled=settings.enable_llm_metadata_extraction,
            model=settings.llm_metadata_model,
            ollama_url=settings.llm_metadata_ollama_url,
            timeout=settings.llm_metadata_timeout,
        )

        logger.info(
            "Initialized Deepgram service",
            language=self.language,
            postprocessing_enabled=True,
            llm_postprocessing_enabled=settings.enable_llm_postprocessing,
            llm_metadata_extraction_enabled=settings.enable_llm_metadata_extraction,
        )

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
        """Transcribe audio file to text using Deepgram.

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

        log.info("Starting Deepgram transcription")
        start_time = time.time()

        try:
            # Validate file
            await self.validate_audio_file(audio_path)

            # Read audio file
            with open(audio_path, "rb") as audio_file:
                buffer_data = audio_file.read()

            log.info(
                "Sending request to Deepgram",
                file_size_mb=len(buffer_data) / (1024*1024),
                model="nova-2",
            )

            # Send request to Deepgram using v5 SDK with keyword arguments
            if not detect_language:
                response = self._client.listen.v1.media.transcribe_file(
                    request=buffer_data,
                    model="nova-2",
                    smart_format=True,
                    punctuate=True,
                    paragraphs=True,
                    utterances=True,
                    language=language,
                )
            else:
                response = self._client.listen.v1.media.transcribe_file(
                    request=buffer_data,
                    model="nova-2",
                    smart_format=True,
                    punctuate=True,
                    paragraphs=True,
                    utterances=True,
                    detect_language=True,
                )

            processing_time = time.time() - start_time

            # Extract results
            results = response.results
            channels = results.channels

            if not channels:
                raise TranscriptionError("No transcription results returned from Deepgram")

            channel = channels[0]
            alternatives = channel.alternatives

            if not alternatives:
                raise TranscriptionError("No transcription alternatives returned")

            alternative = alternatives[0]

            # Extract detected language
            detected_language = language
            if hasattr(results, 'channels') and results.channels:
                if hasattr(results.channels[0], 'detected_language'):
                    detected_language = results.channels[0].detected_language or language

            # ===================================================================
            # TRANSCRIPTION PROCESSING PIPELINE
            # ===================================================================

            # Step 1: Raw Deepgram output
            raw_text = alternative.transcript.strip()
            log.info("=" * 80)
            log.info("📝 TRANSCRIPTION PROCESSING PIPELINE")
            log.info("=" * 80)
            log.info(
                "Step 1: RAW Deepgram Output",
                text_length=len(raw_text),
                text_preview=raw_text[:200] + ("..." if len(raw_text) > 200 else "")
            )
            print(f"\n{'='*80}")
            print(f"📝 STEP 1: RAW DEEPGRAM OUTPUT")
            print(f"{'='*80}")
            print(f"{raw_text[:500]}{'...' if len(raw_text) > 500 else ''}\n")

            # Step 2: Basic post-processing (dictionary corrections)
            corrected_text = self._postprocessor.process(raw_text)
            text_changed = raw_text != corrected_text
            log.info(
                "Step 2: Basic Post-Processing",
                corrections_applied=text_changed,
                text_length=len(corrected_text),
                text_preview=corrected_text[:200] + ("..." if len(corrected_text) > 200 else "")
            )
            if text_changed:
                print(f"\n{'='*80}")
                print(f"📝 STEP 2: BASIC POST-PROCESSING (Dictionary Corrections)")
                print(f"{'='*80}")
                print(f"{corrected_text[:500]}{'...' if len(corrected_text) > 500 else ''}\n")

            # Step 3: LLM post-processing for intelligent corrections (if enabled)
            text_before_llm = corrected_text
            corrected_text = await self._llm_postprocessor.process(corrected_text)
            llm_changed = text_before_llm != corrected_text

            if settings.enable_llm_postprocessing:
                log.info(
                    "Step 3: LLM Post-Processing",
                    corrections_applied=llm_changed,
                    text_length=len(corrected_text),
                    text_preview=corrected_text[:200] + ("..." if len(corrected_text) > 200 else "")
                )
                if llm_changed:
                    print(f"\n{'='*80}")
                    print(f"🤖 STEP 3: LLM POST-PROCESSING (Intelligent Corrections)")
                    print(f"{'='*80}")
                    print(f"{corrected_text[:500]}{'...' if len(corrected_text) > 500 else ''}\n")
                else:
                    print(f"\n⚠️  LLM did not make changes to the text\n")

            print(f"\n{'='*80}")
            print(f"✅ FINAL TRANSCRIPTION")
            print(f"{'='*80}")
            print(f"{corrected_text}\n")
            print(f"{'='*80}\n")

            # Step 4: Extract metadata with LLM (if enabled)
            extracted_metadata = await self._metadata_extractor.extract_metadata(corrected_text)

            # Build transcription segments from words
            segments = []
            words = alternative.words

            # Group words into segments (every 10 words or by punctuation)
            if words:
                segment_words = []
                segment_start = None

                for word_data in words:
                    if segment_start is None:
                        segment_start = word_data.start

                    segment_words.append(word_data.word)

                    # Create segment every 10 words or at punctuation
                    if len(segment_words) >= 10 or word_data.word.endswith((".", "!", "?")):
                        segment_text = " ".join(segment_words)
                        segment_end = word_data.end

                        # Apply post-processing to segment
                        corrected_segment_text = self._postprocessor.process(segment_text)

                        if segment_end > segment_start:
                            segment = TranscriptionSegment(
                                text=corrected_segment_text,
                                start_time=segment_start,
                                end_time=segment_end,
                                confidence=word_data.confidence,
                            )
                            segments.append(segment)

                        segment_words = []
                        segment_start = None

                # Add remaining words as final segment
                if segment_words:
                    segment_text = " ".join(segment_words)
                    segment_end = words[-1].end
                    corrected_segment_text = self._postprocessor.process(segment_text)

                    if segment_end > (segment_start or 0.0):
                        segment = TranscriptionSegment(
                            text=corrected_segment_text,
                            start_time=segment_start or 0.0,
                            end_time=segment_end,
                            confidence=words[-1].confidence,
                        )
                        segments.append(segment)

            # Get audio metadata
            duration = results.channels[0].duration if hasattr(results.channels[0], 'duration') else 0.0
            audio_metadata = AudioMetadata(
                file_path=audio_path,
                format=AudioFormat.from_path(audio_path),
                duration_seconds=duration,
                sample_rate=16000,  # Deepgram standard
                file_size_bytes=audio_path.stat().st_size,
                created_at=datetime.fromtimestamp(audio_path.stat().st_ctime),
                language=detected_language,
            )

            # Create transcription entity
            transcription = Transcription(
                audio_metadata=audio_metadata,
                full_text=corrected_text,  # Use post-processed text
                segments=segments,
                language=detected_language,
                processing_time_seconds=processing_time,
                model_version="deepgram-nova-2+postprocessing",
                metadata=extracted_metadata,  # LLM-extracted metadata
            )

            log.info(
                "Deepgram transcription completed successfully",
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
                "Deepgram transcription failed",
                error=str(e),
                error_type=type(e).__name__,
                processing_time=processing_time,
            )
            raise TranscriptionError(f"Deepgram transcription failed: {e}") from e

    def get_supported_formats(self) -> list[str]:
        """Get list of supported audio formats.

        Returns:
            List of supported file extensions
        """
        return self._supported_formats.copy()
