"""Medical report entity."""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from ..value_objects.patient_info import PatientInfo
from ..value_objects.report_section import ReportSection


class ReportType(str, Enum):
    """Types of medical reports."""

    ECOGRAFIA_ABDOMINAL = "Ecografía Abdominal"
    ECOGRAFIA_CARDIACA = "Ecografía Cardíaca"
    RADIOGRAFIA_TORAX = "Radiografía Tórax"
    ANALISIS_SANGRE = "Análisis de Sangre"
    OTHER = "Otro"


@dataclass
class MedicalReport:
    """Medical report entity.

    This entity represents a complete medical report including patient information,
    examination findings, and conclusions.

    Attributes:
        id: Unique identifier
        report_type: Type of medical report
        patient_info: Patient demographic information
        sections: List of report sections (findings)
        conclusions: Report conclusions
        professional_name: Name of reporting professional
        professional_title: Professional credentials/title
        report_date: Date of report generation
        created_at: Timestamp of report creation
        source_transcription_id: ID of source transcription if applicable
    """

    id: UUID = field(default_factory=uuid4)
    report_type: ReportType = ReportType.ECOGRAFIA_ABDOMINAL
    patient_info: Optional[PatientInfo] = None
    sections: list[ReportSection] = field(default_factory=list)
    conclusions: str = ""
    professional_name: str = "Ana Bastías Bravo"
    professional_title: str = (
        "Médico Veterinario, Universidad Santo Tomás.\n"
        "Diplomado en Imagenología de Pequeños Animales, Universidad de Chile."
    )
    report_date: date = field(default_factory=date.today)
    created_at: datetime = field(default_factory=datetime.now)
    source_transcription_id: Optional[UUID] = None

    def __post_init__(self) -> None:
        """Validate and initialize report."""
        self._sort_sections()

    @property
    def formatted_report_date(self) -> str:
        """Get formatted report date (DD/MM/YY)."""
        return self.report_date.strftime("%d/%m/%y")

    @property
    def is_complete(self) -> bool:
        """Check if report has all required information."""
        if not self.patient_info:
            return False
        if not self.sections:
            return False
        if not self.conclusions.strip():
            return False
        return all(not section.is_empty for section in self.sections if section.required)

    def add_section(self, section: ReportSection) -> None:
        """Add a section to the report.

        Args:
            section: Section to add

        Raises:
            ValueError: If section with same name already exists
        """
        if any(s.name == section.name for s in self.sections):
            raise ValueError(f"Section '{section.name}' already exists in report")

        self.sections.append(section)
        self._sort_sections()

    def update_section(self, name: str, content: str) -> None:
        """Update content of an existing section.

        Args:
            name: Section name to update
            content: New content

        Raises:
            ValueError: If section doesn't exist
        """
        for i, section in enumerate(self.sections):
            if section.name == name:
                # Create new ReportSection (immutable)
                self.sections[i] = ReportSection(
                    name=section.name,
                    content=content,
                    section_type=section.section_type,
                    order=section.order,
                    required=section.required,
                )
                return

        raise ValueError(f"Section '{name}' not found in report")

    def get_section(self, name: str) -> Optional[ReportSection]:
        """Get a section by name.

        Args:
            name: Section name

        Returns:
            ReportSection if found, None otherwise
        """
        for section in self.sections:
            if section.name == name:
                return section
        return None

    def _sort_sections(self) -> None:
        """Sort sections by their order."""
        self.sections.sort()

    def get_missing_sections(self) -> list[str]:
        """Get list of required sections that are empty.

        Returns:
            List of section names that are required but empty
        """
        return [section.name for section in self.sections if section.required and section.is_empty]

    def to_dict(self) -> dict:
        """Convert to dictionary representation.

        Returns:
            Dictionary with report data
        """
        return {
            "id": str(self.id),
            "report_type": self.report_type.value,
            "patient_info": self.patient_info.to_dict() if self.patient_info else None,
            "sections": [
                {"name": s.name, "content": s.content, "order": s.order} for s in self.sections
            ],
            "conclusions": self.conclusions,
            "professional_name": self.professional_name,
            "professional_title": self.professional_title,
            "report_date": self.formatted_report_date,
            "created_at": self.created_at.isoformat(),
            "is_complete": self.is_complete,
            "missing_sections": self.get_missing_sections(),
        }
