"""Transcription endpoints."""

import uuid
from pathlib import Path
from typing import List

import structlog
from fastapi import APIRouter, Depends, HTTPException, status

from src.application.use_cases.transcribe_audio import TranscribeAudioUseCase
from src.domain.entities.transcription import Transcription
from src.domain.exceptions import TranscriptionError, ValidationError

from ..config import api_settings
from ..dependencies import get_transcribe_audio_use_case, get_transcription_repository
from ..models import (
    AudioMetadataResponse,
    ErrorResponse,
    ListResponse,
    TranscribeAudioRequest,
    TranscriptionResponse,
    TranscriptionSegment,
)

router = APIRouter(prefix="/transcribe", tags=["transcription"])
logger = structlog.get_logger()


def convert_transcription_to_response(transcription: Transcription) -> TranscriptionResponse:
    """Convert domain transcription entity to API response.

    Args:
        transcription: Domain transcription entity

    Returns:
        API response model
    """
    return TranscriptionResponse(
        id=transcription.id,
        text=transcription.full_text,
        language=transcription.language,
        duration_seconds=transcription.duration_seconds,
        word_count=transcription.word_count,
        processing_time_seconds=transcription.processing_time_seconds,
        segments=[
            TranscriptionSegment(
                start=seg.start_time,
                end=seg.end_time,
                text=seg.text,
            )
            for seg in transcription.segments
        ],
        metadata=AudioMetadataResponse(
            duration_seconds=transcription.audio_metadata.duration_seconds if transcription.audio_metadata else 0.0,
            format=transcription.audio_metadata.format.value if transcription.audio_metadata else "unknown",
            sample_rate=transcription.audio_metadata.sample_rate if transcription.audio_metadata else None,
            channels=None,  # Not available in domain AudioMetadata
        ) if transcription.audio_metadata else None,
        patient_metadata=transcription.metadata,  # LLM-extracted patient data
        created_at=transcription.created_at,
    )


@router.post("/{file_id}", response_model=TranscriptionResponse)
async def transcribe_audio(
    file_id: uuid.UUID,
    request: TranscribeAudioRequest,
    use_case: TranscribeAudioUseCase = Depends(get_transcribe_audio_use_case),
) -> TranscriptionResponse:
    """Transcribe an uploaded audio file.

    This endpoint processes the audio file using Whisper and returns
    the transcribed text along with metadata and timestamps.

    Args:
        file_id: ID of the uploaded audio file
        request: Transcription parameters
        use_case: Transcription use case dependency

    Returns:
        Transcription result with text and metadata

    Raises:
        HTTPException: If transcription fails
    """
    log = logger.bind(
        file_id=str(file_id),
        language=request.language,
        detect_language=request.detect_language,
    )

    log.info("Received transcription request")

    # Find the uploaded file
    audio_path = None
    for ext in api_settings.allowed_extensions_list:
        potential_path = api_settings.upload_dir / f"{file_id}{ext}"
        if potential_path.exists():
            audio_path = potential_path
            break

    if not audio_path:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Audio file not found: {file_id}",
        )

    try:
        # Execute transcription use case
        transcription = await use_case.execute(
            audio_path=audio_path,
            language=request.language,
            detect_language=request.detect_language,
            save_result=True,
        )

        log.info(
            "Transcription completed successfully",
            transcription_id=str(transcription.id),
            word_count=transcription.word_count,
        )

        return convert_transcription_to_response(transcription)

    except ValidationError as e:
        log.error("Validation error during transcription", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except TranscriptionError as e:
        log.error("Transcription error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Transcription failed: {str(e)}",
        )
    except Exception as e:
        log.error("Unexpected error during transcription", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during transcription",
        )


@router.get("/{transcription_id}", response_model=TranscriptionResponse)
async def get_transcription(
    transcription_id: uuid.UUID,
    repository=Depends(get_transcription_repository),
) -> TranscriptionResponse:
    """Get a specific transcription by ID.

    Args:
        transcription_id: ID of the transcription
        repository: Transcription repository dependency

    Returns:
        Transcription data

    Raises:
        HTTPException: If transcription not found
    """
    log = logger.bind(transcription_id=str(transcription_id))
    log.debug("Retrieving transcription")

    transcription = await repository.get_by_id(transcription_id)
    if not transcription:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transcription not found: {transcription_id}",
        )

    return convert_transcription_to_response(transcription)


@router.get("", response_model=ListResponse)
async def list_transcriptions(
    limit: int = 10,
    offset: int = 0,
    repository=Depends(get_transcription_repository),
) -> ListResponse:
    """List all transcriptions with pagination.

    Args:
        limit: Maximum number of items to return
        offset: Number of items to skip
        repository: Transcription repository dependency

    Returns:
        Paginated list of transcriptions
    """
    log = logger.bind(limit=limit, offset=offset)
    log.debug("Listing transcriptions")

    transcriptions = await repository.list(limit=limit, offset=offset)
    total = await repository.count()

    items = [
        {
            "id": str(t.id),
            "text_preview": t.text[:100] + "..." if len(t.text) > 100 else t.text,
            "language": t.language,
            "word_count": t.word_count,
            "duration_seconds": t.duration_seconds,
            "created_at": t.created_at.isoformat(),
        }
        for t in transcriptions
    ]

    return ListResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
    )


@router.delete("/{transcription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_transcription(
    transcription_id: uuid.UUID,
    repository=Depends(get_transcription_repository),
) -> None:
    """Delete a transcription.

    Args:
        transcription_id: ID of the transcription to delete
        repository: Transcription repository dependency

    Raises:
        HTTPException: If transcription not found
    """
    log = logger.bind(transcription_id=str(transcription_id))
    log.info("Deleting transcription")

    success = await repository.delete(transcription_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transcription not found: {transcription_id}",
        )

    log.info("Transcription deleted successfully")
