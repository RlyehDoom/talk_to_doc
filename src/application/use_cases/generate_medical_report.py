"""Generate medical report use case."""

import structlog
from typing import Optional
from uuid import UUID

from ...domain.entities.medical_report import MedicalReport, ReportType
from ...domain.entities.transcription import Transcription
from ...domain.repositories.report_repository import ReportRepository
from ...domain.repositories.transcription_repository import TranscriptionRepository
from ...domain.value_objects.patient_info import PatientInfo
from ...domain.exceptions import EntityNotFoundError
from ..services.report_generation_service import ReportGenerationService

logger = structlog.get_logger()


class GenerateMedicalReportUseCase:
    """Use case for generating medical reports from transcriptions.

    This encapsulates the business logic for report generation,
    including data extraction, template filling, and persistence.

    Attributes:
        report_service: Service for report generation
        report_repository: Repository for storing reports
        transcription_repository: Repository for retrieving transcriptions
    """

    def __init__(
        self,
        report_service: ReportGenerationService,
        report_repository: ReportRepository,
        transcription_repository: TranscriptionRepository,
    ):
        """Initialize use case with dependencies.

        Args:
            report_service: Report generation service implementation
            report_repository: Report repository implementation
            transcription_repository: Transcription repository implementation
        """
        self.report_service = report_service
        self.report_repository = report_repository
        self.transcription_repository = transcription_repository

    async def execute_from_transcription_id(
        self,
        transcription_id: UUID,
        patient_info: PatientInfo,
        report_type: ReportType = ReportType.ECOGRAFIA_ABDOMINAL,
        save_result: bool = True,
    ) -> MedicalReport:
        """Generate report from a saved transcription.

        Args:
            transcription_id: ID of existing transcription
            patient_info: Patient demographic information
            report_type: Type of report to generate
            save_result: Whether to persist report

        Returns:
            Generated medical report

        Raises:
            EntityNotFoundError: If transcription not found
            ReportGenerationError: If generation fails
        """
        log = logger.bind(
            use_case="generate_report_from_id",
            transcription_id=str(transcription_id),
            report_type=report_type.value,
        )

        log.info("Generating medical report from transcription ID")

        # Retrieve transcription
        transcription = await self.transcription_repository.get_by_id(transcription_id)
        if not transcription:
            raise EntityNotFoundError("Transcription", str(transcription_id))

        return await self.execute_from_transcription(
            transcription=transcription,
            patient_info=patient_info,
            report_type=report_type,
            save_result=save_result,
        )

    async def execute_from_transcription(
        self,
        transcription: Transcription,
        patient_info: PatientInfo,
        report_type: ReportType = ReportType.ECOGRAFIA_ABDOMINAL,
        save_result: bool = True,
    ) -> MedicalReport:
        """Generate report from transcription entity.

        Args:
            transcription: Transcription entity
            patient_info: Patient demographic information
            report_type: Type of report to generate
            save_result: Whether to persist report

        Returns:
            Generated medical report

        Raises:
            ReportGenerationError: If generation fails
        """
        log = logger.bind(
            use_case="generate_report",
            transcription_id=str(transcription.id),
            patient_name=patient_info.name,
            report_type=report_type.value,
        )

        log.info("Generating medical report from transcription")

        # Generate report
        report = await self.report_service.generate_from_transcription(
            transcription=transcription,
            patient_info=patient_info,
            report_type=report_type,
        )

        log.info(
            "Report generated",
            report_id=str(report.id),
            sections_count=len(report.sections),
            is_complete=report.is_complete,
            missing_sections=report.get_missing_sections(),
        )

        # Save if requested
        if save_result:
            await self.report_repository.save(report)
            log.debug("Report saved to repository")

        return report
