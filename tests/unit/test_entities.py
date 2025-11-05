"""Unit tests for entities."""

import pytest
from datetime import date, datetime
from uuid import uuid4

from src.domain.entities.transcription import Transcription
from src.domain.entities.medical_report import MedicalReport, ReportType
from src.domain.value_objects.audio_metadata import TranscriptionSegment
from src.domain.value_objects.patient_info import PatientInfo, Species, Sex
from src.domain.value_objects.report_section import create_standard_section


class TestTranscription:
    """Tests for Transcription entity."""

    def test_create_transcription(self) -> None:
        """Test creating transcription."""
        transcription = Transcription(
            full_text="Test transcription",
            language="es",
        )
        assert transcription.id is not None
        assert transcription.full_text == "Test transcription"
        assert transcription.word_count == 2

    def test_add_segment(self) -> None:
        """Test adding segment to transcription."""
        transcription = Transcription()
        segment = TranscriptionSegment(
            text="Hello world",
            start_time=0.0,
            end_time=2.0,
        )
        transcription.add_segment(segment)
        assert len(transcription.segments) == 1
        assert transcription.full_text == "Hello world"

    def test_add_overlapping_segment(self) -> None:
        """Test adding overlapping segment raises error."""
        transcription = Transcription()
        segment1 = TranscriptionSegment(text="First", start_time=0.0, end_time=2.0)
        segment2 = TranscriptionSegment(text="Second", start_time=1.0, end_time=3.0)

        transcription.add_segment(segment1)
        with pytest.raises(ValueError, match="overlaps"):
            transcription.add_segment(segment2)

    def test_get_text_by_time_range(self) -> None:
        """Test getting text by time range."""
        transcription = Transcription()
        transcription.add_segment(TranscriptionSegment(text="First", start_time=0.0, end_time=2.0))
        transcription.add_segment(TranscriptionSegment(text="Second", start_time=2.0, end_time=4.0))
        transcription.add_segment(TranscriptionSegment(text="Third", start_time=4.0, end_time=6.0))

        text = transcription.get_text_by_time_range(2.0, 6.0)
        assert "Second" in text
        assert "Third" in text
        assert "First" not in text

    def test_to_dict(self) -> None:
        """Test converting transcription to dictionary."""
        transcription = Transcription(full_text="Test", language="es")
        data = transcription.to_dict()
        assert "id" in data
        assert data["full_text"] == "Test"
        assert data["language"] == "es"


class TestMedicalReport:
    """Tests for MedicalReport entity."""

    def test_create_report(self) -> None:
        """Test creating medical report."""
        patient = PatientInfo(
            name="Test Patient",
            species=Species.CANINE,
            breed="Test Breed",
            age="5 años",
            sex=Sex.MALE,
            owner_name="Test Owner",
            exam_date=date.today(),
        )

        report = MedicalReport(
            patient_info=patient,
            report_type=ReportType.ECOGRAFIA_ABDOMINAL,
        )

        assert report.id is not None
        assert report.patient_info == patient
        assert len(report.sections) == 0

    def test_add_section(self) -> None:
        """Test adding section to report."""
        report = MedicalReport()
        section = create_standard_section("Vejiga", "Normal")

        report.add_section(section)
        assert len(report.sections) == 1
        assert report.sections[0].name == "Vejiga"

    def test_add_duplicate_section(self) -> None:
        """Test adding duplicate section raises error."""
        report = MedicalReport()
        section1 = create_standard_section("Vejiga", "Normal")
        section2 = create_standard_section("Vejiga", "Abnormal")

        report.add_section(section1)
        with pytest.raises(ValueError, match="already exists"):
            report.add_section(section2)

    def test_update_section(self) -> None:
        """Test updating section content."""
        report = MedicalReport()
        section = create_standard_section("Vejiga", "Normal")
        report.add_section(section)

        report.update_section("Vejiga", "Updated content")
        updated_section = report.get_section("Vejiga")
        assert updated_section is not None
        assert updated_section.content == "Updated content"

    def test_update_nonexistent_section(self) -> None:
        """Test updating nonexistent section raises error."""
        report = MedicalReport()
        with pytest.raises(ValueError, match="not found"):
            report.update_section("Nonexistent", "Content")

    def test_is_complete(self) -> None:
        """Test report completeness check."""
        patient = PatientInfo(
            name="Test",
            species=Species.CANINE,
            breed="Test",
            age="5 años",
            sex=Sex.MALE,
            owner_name="Owner",
            exam_date=date.today(),
        )

        report = MedicalReport(patient_info=patient)
        assert not report.is_complete  # No sections

        report.add_section(create_standard_section("Vejiga", "Normal"))
        assert not report.is_complete  # No conclusions

        report.conclusions = "Everything normal"
        assert not report.is_complete  # Not all required sections

    def test_get_missing_sections(self) -> None:
        """Test getting missing sections."""
        report = MedicalReport()
        report.add_section(create_standard_section("Vejiga", "Normal"))
        report.add_section(create_standard_section("Hígado", ""))  # Empty

        missing = report.get_missing_sections()
        assert "Hígado" in missing
        assert "Vejiga" not in missing

    def test_to_dict(self) -> None:
        """Test converting report to dictionary."""
        patient = PatientInfo(
            name="Test",
            species=Species.CANINE,
            breed="Test",
            age="5 años",
            sex=Sex.MALE,
            owner_name="Owner",
            exam_date=date.today(),
        )

        report = MedicalReport(patient_info=patient, conclusions="Test conclusions")
        data = report.to_dict()

        assert "id" in data
        assert data["patient_info"]["nombre"] == "Test"
        assert data["conclusions"] == "Test conclusions"
        assert "is_complete" in data
