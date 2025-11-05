"""Report section value objects."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class SectionType(str, Enum):
    """Types of report sections."""

    ORGAN = "organ"
    SYSTEM = "system"
    CONCLUSION = "conclusion"
    OTHER = "other"


@dataclass(frozen=True)
class ReportSection:
    """A section of a medical report.

    Attributes:
        name: Section name (e.g., "Vejiga", "Hígado")
        content: Section text content
        section_type: Type of section
        order: Display order in report
        required: Whether this section is required
    """

    name: str
    content: str
    section_type: SectionType = SectionType.ORGAN
    order: int = 0
    required: bool = True

    def __post_init__(self) -> None:
        """Validate section data."""
        if not self.name.strip():
            raise ValueError("Section name cannot be empty")
        if self.order < 0:
            raise ValueError("Section order must be non-negative")

    @property
    def is_empty(self) -> bool:
        """Check if section content is empty."""
        return not self.content.strip()

    def __lt__(self, other: "ReportSection") -> bool:
        """Compare sections by order for sorting."""
        if not isinstance(other, ReportSection):
            return NotImplemented
        return self.order < other.order


# Standard ecographic abdomen sections with default order
STANDARD_ECO_ABD_SECTIONS = [
    "Vejiga",
    "Uretra",
    "Reproductivo",
    "Bazo",
    "Riñón izquierdo",
    "Riñón derecho",
    "Estómago",
    "Duodeno",
    "Yeyuno",
    "Íleon",
    "Colon",
    "Hígado",
    "Vesícula biliar",
    "Linfonodos",
    "Páncreas",
    "Adrenal izquierda",
    "Adrenal derecha",
    "Cavidad peritoneal",
    "Otros",
    "Imagen diafragmática",
]


def create_standard_section(name: str, content: str = "") -> ReportSection:
    """Create a standard ecographic abdomen section.

    Args:
        name: Section name
        content: Section content

    Returns:
        ReportSection with appropriate order

    Raises:
        ValueError: If section name is not in standard list
    """
    if name not in STANDARD_ECO_ABD_SECTIONS:
        raise ValueError(
            f"Section '{name}' is not a standard ecographic abdomen section. "
            f"Valid sections: {', '.join(STANDARD_ECO_ABD_SECTIONS)}"
        )

    order = STANDARD_ECO_ABD_SECTIONS.index(name)
    return ReportSection(
        name=name, content=content, section_type=SectionType.ORGAN, order=order, required=True
    )
