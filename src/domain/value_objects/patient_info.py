"""Patient information value objects."""

from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from typing import Optional


class Species(str, Enum):
    """Veterinary species."""

    CANINE = "Canino"
    FELINE = "Felino"
    EQUINE = "Equino"
    BOVINE = "Bovino"
    OTHER = "Otro"


class Sex(str, Enum):
    """Biological sex."""

    MALE = "Macho"
    FEMALE = "Hembra"
    CASTRATED_MALE = "Macho Castrado"
    SPAYED_FEMALE = "Hembra Castrada"


@dataclass(frozen=True)
class PatientInfo:
    """Patient demographic and identification information.

    Attributes:
        name: Patient name
        species: Animal species
        breed: Breed/race
        age: Age as string (e.g., "5 años", "3 meses")
        sex: Biological sex
        owner_name: Owner/proprietor name
        exam_date: Date of examination
        requesting_doctor: Doctor who requested the exam
        clinical_history: Clinical background/history
    """

    name: str
    species: Species
    breed: str
    age: str
    sex: Sex
    owner_name: str
    exam_date: date
    requesting_doctor: str = "CO"
    clinical_history: str = "General."

    def __post_init__(self) -> None:
        """Validate patient information."""
        if not self.name.strip():
            raise ValueError("Patient name cannot be empty")
        if not self.owner_name.strip():
            raise ValueError("Owner name cannot be empty")
        if self.exam_date > date.today():
            raise ValueError("Exam date cannot be in the future")

    @property
    def formatted_exam_date(self) -> str:
        """Get formatted exam date (DD/MM/YY)."""
        return self.exam_date.strftime("%d/%m/%y")

    def to_dict(self) -> dict[str, str]:
        """Convert to dictionary for template filling.

        Returns:
            Dictionary with patient information
        """
        return {
            "nombre": self.name,
            "especie": self.species.value,
            "raza": self.breed,
            "edad": self.age,
            "sexo": self.sex.value,
            "propietario": self.owner_name,
            "fecha_examen": self.formatted_exam_date,
            "doctor_solicitante": self.requesting_doctor,
            "antecedentes": self.clinical_history,
        }
