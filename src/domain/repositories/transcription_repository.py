"""Transcription repository interface."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from uuid import UUID

from ..entities.transcription import Transcription


class TranscriptionRepository(ABC):
    """Repository interface for transcription persistence.

    This interface defines the contract for storing and retrieving
    transcriptions, following the Repository pattern.
    """

    @abstractmethod
    async def save(self, transcription: Transcription) -> None:
        """Save a transcription.

        Args:
            transcription: Transcription to save

        Raises:
            RepositoryError: If save operation fails
        """
        pass

    @abstractmethod
    async def get_by_id(self, transcription_id: UUID) -> Optional[Transcription]:
        """Retrieve a transcription by ID.

        Args:
            transcription_id: Unique identifier

        Returns:
            Transcription if found, None otherwise

        Raises:
            RepositoryError: If retrieval operation fails
        """
        pass

    @abstractmethod
    async def delete(self, transcription_id: UUID) -> bool:
        """Delete a transcription.

        Args:
            transcription_id: Unique identifier

        Returns:
            True if deleted, False if not found

        Raises:
            RepositoryError: If delete operation fails
        """
        pass

    @abstractmethod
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
        pass

    @abstractmethod
    async def find_by_audio_path(self, audio_path: Path) -> Optional[Transcription]:
        """Find transcription by audio file path.

        Args:
            audio_path: Path to audio file

        Returns:
            Transcription if found, None otherwise

        Raises:
            RepositoryError: If search operation fails
        """
        pass
