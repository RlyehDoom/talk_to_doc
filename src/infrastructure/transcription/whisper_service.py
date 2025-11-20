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
from .transcription_postprocessor import TranscriptionPostProcessor
from .llm_postprocessor import LLMPostProcessor
from .llm_metadata_extractor import LLMMetadataExtractor
import logging

logger = structlog.get_logger()

# Reduce Whisper's verbose logging
logging.getLogger("whisper").setLevel(logging.WARNING)
logging.getLogger("faster_whisper").setLevel(logging.WARNING)

# Disable Numba JIT compilation warnings and verbose output
logging.getLogger("numba").setLevel(logging.ERROR)
import os
os.environ["NUMBA_DISABLE_JIT"] = "0"  # Keep JIT enabled but reduce output
os.environ["NUMBA_WARNINGS"] = "0"     # Disable warnings
import warnings
warnings.filterwarnings("ignore", category=Warning, module="numba")

# Veterinary-specific prompt to guide Whisper towards correct terminology
# Comprehensive prompt with medical terms, patient data format, and common phrases
VETERINARY_PROMPT = (
    # Patient identification format
    "Paciente canino, paciente canina, paciente felino, paciente felina. "
    "Raza mestiza, raza pura, raza labrador, raza golden retriever, raza pastor alemán, raza beagle. "
    "Edad un año, dos años, tres años, cuatro años, cinco años, seis años, siete años, ocho años, "
    "nueve años, diez años, once años, doce años. "
    "Edad tres meses, seis meses, nueve meses, doce meses. "
    "Sexo masculino, sexo femenino, macho, hembra, macho castrado, hembra castrada. "
    "Propietario, propietaria. Doctor solicitante, médico veterinario solicitante. "
    "Fecha de examen. "

    # Report structure
    "Informe de ecografía veterinaria abdominal completa. "
    "Evaluación ecográfica de órganos abdominales. "

    # Anatomical terms - organs
    "Vejiga urinaria, riñón izquierdo, riñón derecho, bazo, hígado, "
    "páncreas, estómago, duodeno, yeyuno, íleon, colon, vesícula biliar. "
    "Próstata, útero, ovario izquierdo, ovario derecho. "
    "Glándula adrenal izquierda, glándula adrenal derecha. "
    "Cavidad peritoneal, cavidad abdominal, espacio diafragmático. "

    # Descriptive medical terms
    "Ecogenicidad normal, ecotextura homogénea, ecotextura heterogénea. "
    "Arquitectura cortico-medular conservada, parénquima homogéneo, parénquima heterogéneo. "
    "Contornos regulares, contornos irregulares. "
    "Diámetro normal, diámetro aumentado, diámetro disminuido. "
    "Espesor parietal normal, espesor parietal aumentado. "
    "Distensión normal, distensión moderada, semidistendido. "
    "Motilidad conservada, motilidad disminuida, motilidad aumentada. "
    "Patrón mucoso conservado, patrón mucoso alterado. "

    # Findings and conditions
    "Normal, aumentado de tamaño, disminuido de tamaño. "
    "Pletórica de contenido, semipletórica de contenido, vacía. "
    "Anecoico, anecoica, hiperecogénico, hiperecogénica, hipoecogénico, hipoecogénica. "
    "Contenido particulado, contenido semisólido, sedimento, sin sedimento. "
    "Líquido libre, líquido libre ausente. "
    "Masas, sin masas, linfonodos normales, linfonodos aumentados. "
    "Vascularización intrahepática normal, sistema portal normal. "

    # Common veterinary phrases
    "Sin alteraciones ecográficas evidentes. "
    "Dentro de los parámetros normales. "
    "No se observan cambios significativos. "
)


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
            "Initialized Whisper service",
            model_size=self.model_size,
            device=self.device,
            postprocessing_enabled=True,
            llm_postprocessing_enabled=settings.enable_llm_postprocessing,
            llm_metadata_extraction_enabled=settings.enable_llm_metadata_extraction,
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

            # Prepare transcription options with quality optimizations
            transcribe_options = {
                "verbose": False,
                "word_timestamps": True,

                # Veterinary-specific prompt to guide transcription
                "initial_prompt": VETERINARY_PROMPT,

                # Quality optimization parameters (balanced for speed)
                "task": "transcribe",                    # Force transcription (not translation)
                "temperature": 0.0,                      # Maximum consistency, no randomness
                "beam_size": 5,                          # Balanced beam search (faster, good quality)
                "best_of": 5,                            # Balanced candidates (faster, good quality)
                "patience": 1.5,                         # Reduced wait time (faster)
                "length_penalty": 1.0,                   # Don't penalize longer outputs

                # Quality detection parameters
                "compression_ratio_threshold": 1.5,      # Detect repetitions (lowered from 2.0 to be more aggressive)
                "logprob_threshold": -1.0,               # Detect low confidence (default: -1.0)
                "no_speech_threshold": 0.5,              # Detect silence/noise (default: 0.6)

                # Context parameters
                "condition_on_previous_text": False,     # Disable context to prevent repetition loops

                # Performance optimization (use FP16 on GPU for speed)
                "fp16": True if self.device == "cuda" else False,
            }

            if not detect_language:
                # Validate language code
                if language not in LANGUAGES:
                    raise ValidationError(
                        f"Unsupported language: {language}. "
                        f"Supported: {', '.join(LANGUAGES.keys())}"
                    )
                transcribe_options["language"] = language

            # Log transcription parameters for debugging
            log.info(
                "Running Whisper transcription with optimized parameters",
                model_size=self.model_size,
                device=self.device,
                language=transcribe_options.get("language", "auto-detect"),
                temperature=transcribe_options["temperature"],
                beam_size=transcribe_options["beam_size"],
                best_of=transcribe_options["best_of"],
                prompt_length=len(VETERINARY_PROMPT),
            )

            # Perform transcription
            result = model.transcribe(str(audio_path), **transcribe_options)

            processing_time = time.time() - start_time

            # Extract detected language
            detected_language = result.get("language", language)

            # ===================================================================
            # TRANSCRIPTION PROCESSING PIPELINE
            # ===================================================================

            # Step 1: Raw Whisper output
            raw_text = result["text"].strip()
            log.info("=" * 80)
            log.info("📝 TRANSCRIPTION PROCESSING PIPELINE")
            log.info("=" * 80)
            log.info(
                "Step 1: RAW Whisper Output",
                text_length=len(raw_text),
                text_preview=raw_text[:200] + ("..." if len(raw_text) > 200 else "")
            )
            print(f"\n{'='*80}")
            print(f"📝 STEP 1: RAW WHISPER OUTPUT")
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

            # Build transcription segments with post-processing
            segments = []
            for segment_data in result.get("segments", []):
                # Apply post-processing to each segment
                raw_segment_text = segment_data["text"].strip()
                corrected_segment_text = self._postprocessor.process(raw_segment_text)

                # Validate timestamps to avoid ValueError
                start_time = segment_data["start"]
                end_time = segment_data["end"]

                # Skip segments with invalid timestamps
                if end_time <= start_time:
                    log.warning(
                        "Skipping segment with invalid timestamps",
                        start_time=start_time,
                        end_time=end_time,
                        text_preview=corrected_segment_text[:50]
                    )
                    continue

                try:
                    segment = TranscriptionSegment(
                        text=corrected_segment_text,
                        start_time=start_time,
                        end_time=end_time,
                        confidence=1.0,  # Whisper doesn't provide per-segment confidence
                    )
                    segments.append(segment)
                except ValueError as e:
                    log.warning(
                        "Failed to create segment, skipping",
                        error=str(e),
                        start_time=start_time,
                        end_time=end_time
                    )
                    continue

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
            # Note: segments list may be empty if all segments had invalid timestamps
            transcription = Transcription(
                audio_metadata=audio_metadata,
                full_text=corrected_text,  # Use post-processed text
                segments=segments,
                language=detected_language,
                processing_time_seconds=processing_time,
                model_version=f"whisper-{self.model_size}+postprocessing",
                metadata=extracted_metadata,  # LLM-extracted metadata
            )

            if len(segments) == 0 and len(result.get("segments", [])) > 0:
                log.warning(
                    "All segments had invalid timestamps, returning transcription without segments",
                    total_attempted_segments=len(result.get("segments", []))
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
