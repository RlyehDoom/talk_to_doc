"""File upload endpoints."""

import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional

import structlog
from fastapi import APIRouter, File, HTTPException, UploadFile, status

from ..config import api_settings
from ..models import ErrorResponse, UploadResponse

router = APIRouter(prefix="/upload", tags=["upload"])
logger = structlog.get_logger()


def validate_audio_file(filename: str, content_type: Optional[str] = None) -> None:
    """Validate audio file format and type.

    Args:
        filename: Name of the uploaded file
        content_type: MIME type of the file

    Raises:
        HTTPException: If file is invalid
    """
    # Check file extension
    file_ext = Path(filename).suffix.lower()
    if file_ext not in api_settings.allowed_extensions_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file extension. Allowed: {', '.join(api_settings.allowed_extensions_list)}",
        )

    # Check MIME type if provided
    if content_type:
        valid_mime_types = [
            "audio/mpeg",
            "audio/wav",
            "audio/x-wav",
            "audio/mp4",
            "audio/x-m4a",
            "audio/flac",
            "audio/ogg",
            "audio/webm",
        ]
        if not any(content_type.startswith(mime) for mime in valid_mime_types):
            logger.warning(
                "Unexpected MIME type",
                content_type=content_type,
                filename=filename,
            )


async def save_upload_file(upload_file: UploadFile, destination: Path) -> int:
    """Save uploaded file to destination.

    Args:
        upload_file: Uploaded file object
        destination: Destination path

    Returns:
        Number of bytes written

    Raises:
        HTTPException: If save fails
    """
    try:
        bytes_written = 0
        chunk_size = 1024 * 1024  # 1MB chunks

        with open(destination, "wb") as f:
            while chunk := await upload_file.read(chunk_size):
                f.write(chunk)
                bytes_written += len(chunk)

                # Check size limit
                if bytes_written > api_settings.max_upload_size_bytes:
                    # Clean up partial file
                    destination.unlink(missing_ok=True)
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail=f"File too large. Maximum size: {api_settings.max_upload_size_mb}MB",
                    )

        return bytes_written

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Failed to save upload file", error=str(e), destination=str(destination))
        # Clean up on error
        destination.unlink(missing_ok=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to save uploaded file",
        )


@router.post("", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_audio_file(
    file: UploadFile = File(..., description="Audio file to upload"),
) -> UploadResponse:
    """Upload an audio file for transcription.

    This endpoint accepts audio files and stores them temporarily
    for processing. The file is validated for format and size.

    Args:
        file: Audio file to upload

    Returns:
        Upload confirmation with file ID

    Raises:
        HTTPException: If upload fails or file is invalid
    """
    log = logger.bind(
        filename=file.filename,
        content_type=file.content_type,
    )

    log.info("Received file upload request")

    # Validate file
    validate_audio_file(file.filename or "unknown", file.content_type)

    # Generate unique file ID
    file_id = uuid.uuid4()
    file_ext = Path(file.filename or "").suffix.lower()
    safe_filename = f"{file_id}{file_ext}"
    destination = api_settings.upload_dir / safe_filename

    log.debug("Saving uploaded file", file_id=str(file_id), destination=str(destination))

    # Save file
    bytes_written = await save_upload_file(file, destination)

    log.info(
        "File uploaded successfully",
        file_id=str(file_id),
        size_bytes=bytes_written,
    )

    return UploadResponse(
        file_id=file_id,
        filename=file.filename or safe_filename,
        size_bytes=bytes_written,
        mime_type=file.content_type or "application/octet-stream",
        upload_time=datetime.utcnow(),
    )


@router.delete("/{file_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_uploaded_file(file_id: uuid.UUID) -> None:
    """Delete an uploaded file.

    Args:
        file_id: ID of the file to delete

    Raises:
        HTTPException: If file not found or deletion fails
    """
    log = logger.bind(file_id=str(file_id))

    log.info("Received file deletion request")

    # Find file with any extension
    found = False
    for ext in api_settings.allowed_extensions_list:
        file_path = api_settings.upload_dir / f"{file_id}{ext}"
        if file_path.exists():
            try:
                file_path.unlink()
                found = True
                log.info("File deleted successfully")
                break
            except Exception as e:
                log.error("Failed to delete file", error=str(e))
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Failed to delete file",
                )

    if not found:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"File not found: {file_id}",
        )
