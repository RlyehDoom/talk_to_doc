"""DOCX-based report generation service."""

import re
from pathlib import Path
from typing import Optional

import structlog
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

from ...application.services.report_generation_service import ReportGenerationService
from ...domain.entities.medical_report import MedicalReport, ReportType
from ...domain.entities.transcription import Transcription
from ...domain.value_objects.patient_info import PatientInfo
from ...domain.value_objects.report_section import (
    ReportSection,
    create_standard_section,
    STANDARD_ECO_ABD_SECTIONS,
)
from ..config import settings

logger = structlog.get_logger()


class ReportGenerationError(Exception):
    """Raised when report generation fails."""

    pass


class TemplateError(Exception):
    """Raised when template processing fails."""

    pass


class ExtractionError(Exception):
    """Raised when data extraction fails."""

    pass


class DocxReportService(ReportGenerationService):
    """Report generation service using python-docx.

    This implementation handles medical report generation, template filling,
    and structured data extraction from transcriptions.

    Attributes:
        template_dir: Directory containing report templates
    """

    def __init__(self, template_dir: Optional[Path] = None):
        """Initialize DOCX report service.

        Args:
            template_dir: Directory for templates (uses config if None)
        """
        self.template_dir = template_dir or settings.template_dir
        logger.info("Initialized DOCX report service", template_dir=str(self.template_dir))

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
        log = logger.bind(
            transcription_id=str(transcription.id),
            patient_name=patient_info.name,
            report_type=report_type.value,
        )

        log.info("Generating report from transcription")

        try:
            # Extract structured data from transcription
            sections_data = await self.extract_structured_data(transcription.full_text)

            # Create report sections
            sections = []
            for section_name in STANDARD_ECO_ABD_SECTIONS:
                content = sections_data.get(section_name, "")
                section = create_standard_section(section_name, content)
                sections.append(section)

            # Extract conclusions (usually at the end of transcription)
            conclusions = self._extract_conclusions(transcription.full_text)

            # Create report entity
            report = MedicalReport(
                report_type=report_type,
                patient_info=patient_info,
                sections=sections,
                conclusions=conclusions,
                source_transcription_id=transcription.id,
            )

            log.info(
                "Report generated",
                report_id=str(report.id),
                sections_filled=sum(1 for s in sections if not s.is_empty),
                total_sections=len(sections),
            )

            return report

        except Exception as e:
            log.error("Report generation failed", error=str(e), error_type=type(e).__name__)
            raise ReportGenerationError(f"Failed to generate report: {e}") from e

    async def fill_report_template(
        self,
        template_path: Path,
        patient_info: PatientInfo,
        sections_data: dict[str, str],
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
        log = logger.bind(template_path=str(template_path), patient_name=patient_info.name)

        log.info("Filling report template")

        try:
            # Validate template exists
            if not template_path.exists():
                raise TemplateError(f"Template not found: {template_path}")

            # Create sections
            sections = []
            for section_name in STANDARD_ECO_ABD_SECTIONS:
                content = sections_data.get(section_name, "")
                section = create_standard_section(section_name, content)
                sections.append(section)

            # Create report
            report = MedicalReport(
                report_type=ReportType.ECOGRAFIA_ABDOMINAL,
                patient_info=patient_info,
                sections=sections,
                conclusions=sections_data.get("Conclusiones", ""),
            )

            log.info("Template filled successfully", report_id=str(report.id))

            return report

        except Exception as e:
            log.error("Template filling failed", error=str(e), error_type=type(e).__name__)
            raise TemplateError(f"Failed to fill template: {e}") from e

    async def extract_structured_data(self, transcription_text: str) -> dict[str, str]:
        """Extract structured data from transcription text.

        Uses pattern matching to identify organs/systems and their descriptions.

        Args:
            transcription_text: Raw transcription text

        Returns:
            Dictionary mapping section names to extracted content

        Raises:
            ExtractionError: If extraction fails
        """
        log = logger.bind(text_length=len(transcription_text))
        log.info("Extracting structured data from transcription")

        try:
            sections_data: dict[str, str] = {}

            # Normalize text
            text = transcription_text.strip()

            # Extract each standard section using pattern matching
            for section_name in STANDARD_ECO_ABD_SECTIONS:
                content = self._extract_section_content(text, section_name)
                if content:
                    sections_data[section_name] = content

            log.info(
                "Data extraction completed",
                sections_extracted=len(sections_data),
                total_sections=len(STANDARD_ECO_ABD_SECTIONS),
            )

            return sections_data

        except Exception as e:
            log.error("Data extraction failed", error=str(e), error_type=type(e).__name__)
            raise ExtractionError(f"Failed to extract structured data: {e}") from e

    def _extract_section_content(self, text: str, section_name: str) -> str:
        """Extract content for a specific section.

        Args:
            text: Full transcription text
            section_name: Name of section to extract

        Returns:
            Extracted content or empty string
        """
        # Create pattern to match section
        # Looks for section name followed by colon and captures until next section
        pattern = rf"{re.escape(section_name)}\s*:\s*([^\.]+(?:\.[^\.]*?(?=\s+[A-Z][a-zá-ú]+\s*:|$))?)"

        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if match:
            content = match.group(1).strip()
            # Clean up the content
            content = re.sub(r"\s+", " ", content)  # Normalize whitespace
            return content

        return ""

    def _extract_conclusions(self, text: str) -> str:
        """Extract conclusions section from transcription.

        Args:
            text: Full transcription text

        Returns:
            Extracted conclusions or empty string
        """
        # Look for conclusions section at end of text
        pattern = r"conclusiones?\s*:\s*(.+?)(?:\n\n|$)"
        match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)

        if match:
            conclusions = match.group(1).strip()
            return re.sub(r"\s+", " ", conclusions)

        return ""
