"""In-memory transcription repository implementation."""

from pathlib import Path
from typing import Optional
from uuid import UUID

import structlog

from ...domain.entities.transcription import Transcription
from ...domain.exceptions import RepositoryError
from ...domain.repositories.transcription_repository import TranscriptionRepository

logger = structlog.get_logger()


class InMemoryTranscriptionRepository(TranscriptionRepository):
    """In-memory implementation of transcription repository.

    This implementation stores transcriptions in memory, suitable for
    development and testing. For production, use a persistent storage backend.

    Attributes:
        _storage: Dictionary storing transcriptions by ID
    """

    def __init__(self) -> None:
        """Initialize repository with empty storage."""
        self._storage: dict[UUID, Transcription] = {}
        logger.info("Initialized in-memory transcription repository")

    async def save(self, transcription: Transcription) -> None:
        """Save a transcription.

        Args:
            transcription: Transcription to save

        Raises:
            RepositoryError: If save operation fails
        """
        try:
            self._storage[transcription.id] = transcription
            logger.debug(
                "Transcription saved",
                transcription_id=str(transcription.id),
                total_count=len(self._storage),
            )
        except Exception as e:
            logger.error(
                "Failed to save transcription",
                transcription_id=str(transcription.id),
                error=str(e),
            )
            raise RepositoryError(f"Failed to save transcription: {e}") from e

    async def get_by_id(self, transcription_id: UUID) -> Optional[Transcription]:
        """Retrieve a transcription by ID.

        Args:
            transcription_id: Unique identifier

        Returns:
            Transcription if found, None otherwise

        Raises:
            RepositoryError: If retrieval operation fails
        """
        try:
            transcription = self._storage.get(transcription_id)
            logger.debug(
                "Transcription lookup",
                transcription_id=str(transcription_id),
                found=transcription is not None,
            )
            return transcription
        except Exception as e:
            logger.error(
                "Failed to retrieve transcription",
                transcription_id=str(transcription_id),
                error=str(e),
            )
            raise RepositoryError(f"Failed to retrieve transcription: {e}") from e

    async def delete(self, transcription_id: UUID) -> bool:
        """Delete a transcription.

        Args:
            transcription_id: Unique identifier

        Returns:
            True if deleted, False if not found

        Raises:
            RepositoryError: If delete operation fails
        """
        try:
            if transcription_id in self._storage:
                del self._storage[transcription_id]
                logger.info(
                    "Transcription deleted",
                    transcription_id=str(transcription_id),
                    remaining_count=len(self._storage),
                )
                return True
            logger.debug("Transcription not found for deletion", transcription_id=str(transcription_id))
            return False
        except Exception as e:
            logger.error(
                "Failed to delete transcription",
                transcription_id=str(transcription_id),
                error=str(e),
            )
            raise RepositoryError(f"Failed to delete transcription: {e}") from e

    async def list_all(self, limit: int = 100, offset: int = 0) -> list[Transcription]:
        """List all transcriptions with pagination.

        Args:
            limit: Maximum number of results
            offset: Number of results to skip

        Returns:
            List of transcriptions

        Raises:
            RepositoryError: If list operation fails
        """
        try:
            all_transcriptions = sorted(
                self._storage.values(),
                key=lambda t: t.created_at,
                reverse=True,
            )
            paginated = all_transcriptions[offset : offset + limit]
            logger.debug(
                "Listed transcriptions",
                total_count=len(self._storage),
                returned_count=len(paginated),
                limit=limit,
                offset=offset,
            )
            return paginated
        except Exception as e:
            logger.error("Failed to list transcriptions", error=str(e))
            raise RepositoryError(f"Failed to list transcriptions: {e}") from e

    async def find_by_audio_path(self, audio_path: Path) -> Optional[Transcription]:
        """Find transcription by audio file path.

        Args:
            audio_path: Path to audio file

        Returns:
            Transcription if found, None otherwise

        Raises:
            RepositoryError: If search operation fails
        """
        try:
            for transcription in self._storage.values():
                if (
                    transcription.audio_metadata
                    and transcription.audio_metadata.file_path == audio_path
                ):
                    logger.debug(
                        "Found transcription by audio path",
                        audio_path=str(audio_path),
                        transcription_id=str(transcription.id),
                    )
                    return transcription
            logger.debug("No transcription found for audio path", audio_path=str(audio_path))
            return None
        except Exception as e:
            logger.error(
                "Failed to search transcription by audio path",
                audio_path=str(audio_path),
                error=str(e),
            )
            raise RepositoryError(f"Failed to search by audio path: {e}") from e
