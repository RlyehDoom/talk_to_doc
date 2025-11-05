"""Export report to DOCX use case."""

import structlog
from pathlib import Path
from uuid import UUID

from ...domain.exceptions import EntityNotFoundError
from ...domain.repositories.report_repository import ReportRepository

logger = structlog.get_logger()


class ExportReportToDocxUseCase:
    """Use case for exporting medical reports to Word documents.

    This encapsulates the business logic for report export,
    ensuring proper formatting and file handling.

    Attributes:
        report_repository: Repository for retrieving and exporting reports
    """

    def __init__(self, report_repository: ReportRepository):
        """Initialize use case with dependencies.

        Args:
            report_repository: Report repository implementation
        """
        self.report_repository = report_repository

    async def execute(
        self,
        report_id: UUID,
        output_path: Path,
        overwrite: bool = False,
    ) -> Path:
        """Export report to Word document.

        Args:
            report_id: ID of report to export
            output_path: Destination file path
            overwrite: Whether to overwrite existing file

        Returns:
            Path to created document

        Raises:
            EntityNotFoundError: If report not found
            FileExistsError: If file exists and overwrite is False
            ExportError: If export fails
        """
        log = logger.bind(
            use_case="export_report_to_docx",
            report_id=str(report_id),
            output_path=str(output_path),
        )

        log.info("Exporting report to DOCX")

        # Check if report exists
        report = await self.report_repository.get_by_id(report_id)
        if not report:
            raise EntityNotFoundError("MedicalReport", str(report_id))

        # Check if output file exists
        if output_path.exists() and not overwrite:
            raise FileExistsError(
                f"Output file already exists: {output_path}. Use overwrite=True to replace."
            )

        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Export report
        result_path = await self.report_repository.export_to_docx(
            report_id=report_id,
            output_path=output_path,
        )

        log.info("Report exported successfully", result_path=str(result_path))

        return result_path
