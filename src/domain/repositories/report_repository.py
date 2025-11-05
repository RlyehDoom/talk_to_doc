"""Report repository interface."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from uuid import UUID

from ..entities.medical_report import MedicalReport, ReportType


class ReportRepository(ABC):
    """Repository interface for medical report persistence.

    This interface defines the contract for storing, retrieving,
    and exporting medical reports.
    """

    @abstractmethod
    async def save(self, report: MedicalReport) -> None:
        """Save a medical report.

        Args:
            report: Report to save

        Raises:
            RepositoryError: If save operation fails
        """
        pass

    @abstractmethod
    async def get_by_id(self, report_id: UUID) -> Optional[MedicalReport]:
        """Retrieve a report by ID.

        Args:
            report_id: Unique identifier

        Returns:
            MedicalReport if found, None otherwise

        Raises:
            RepositoryError: If retrieval operation fails
        """
        pass

    @abstractmethod
    async def delete(self, report_id: UUID) -> bool:
        """Delete a report.

        Args:
            report_id: Unique identifier

        Returns:
            True if deleted, False if not found

        Raises:
            RepositoryError: If delete operation fails
        """
        pass

    @abstractmethod
    async def list_all(self, limit: int = 100, offset: int = 0) -> list[MedicalReport]:
        """List all reports with pagination.

        Args:
            limit: Maximum number of results
            offset: Number of results to skip

        Returns:
            List of reports

        Raises:
            RepositoryError: If list operation fails
        """
        pass

    @abstractmethod
    async def find_by_patient_name(self, patient_name: str) -> list[MedicalReport]:
        """Find reports by patient name.

        Args:
            patient_name: Patient name to search

        Returns:
            List of matching reports

        Raises:
            RepositoryError: If search operation fails
        """
        pass

    @abstractmethod
    async def export_to_docx(self, report_id: UUID, output_path: Path) -> Path:
        """Export report to Word document.

        Args:
            report_id: Report identifier
            output_path: Destination file path

        Returns:
            Path to created document

        Raises:
            RepositoryError: If export operation fails
            ValueError: If report not found
        """
        pass
