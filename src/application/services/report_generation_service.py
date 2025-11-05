"""Report generation service interface."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional
from uuid import UUID

from ...domain.entities.medical_report import MedicalReport, ReportType
from ...domain.entities.transcription import Transcription
from ...domain.value_objects.patient_info import PatientInfo


class ReportGenerationService(ABC):
    """Service interface for medical report generation.

    This follows the Strategy pattern to support different
    report types and generation methods.
    """

    @abstractmethod
    async def generate_from_transcription(
        self,
        transcription: Transcription,
        patient_info: PatientInfo,
        report_type: ReportType,
    ) -> MedicalReport:
        """Generate medical report from transcription.

        Args:
            transcription: Source transcription
            patient_info: Patient demographic information
            report_type: Type of report to generate

        Returns:
            Generated medical report

        Raises:
            ReportGenerationError: If generation fails
        """
        pass

    @abstractmethod
    async def fill_report_template(
        self, template_path: Path, patient_info: PatientInfo, sections_data: dict[str, str]
    ) -> MedicalReport:
        """Fill a report template with data.

        Args:
            template_path: Path to template document
            patient_info: Patient information
            sections_data: Dictionary mapping section names to content

        Returns:
            Filled medical report

        Raises:
            TemplateError: If template processing fails
        """
        pass

    @abstractmethod
    async def extract_structured_data(self, transcription_text: str) -> dict[str, str]:
        """Extract structured data from transcription text.

        Uses NLP to identify organs/systems and their descriptions.

        Args:
            transcription_text: Raw transcription text

        Returns:
            Dictionary mapping section names to extracted content

        Raises:
            ExtractionError: If extraction fails
        """
        pass
