"""Unit tests for value objects."""

import pytest
from datetime import date, datetime
from pathlib import Path

from src.domain.value_objects.audio_metadata import (
    AudioFormat,
    AudioMetadata,
    TranscriptionSegment,
)
from src.domain.value_objects.patient_info import PatientInfo, Species, Sex
from src.domain.value_objects.report_section import (
    ReportSection,
    SectionType,
    create_standard_section,
)
from src.domain.exceptions import ValidationError


class TestAudioFormat:
    """Tests for AudioFormat."""

    def test_from_path_valid_formats(self) -> None:
        """Test extracting format from valid file paths."""
        assert AudioFormat.from_path(Path("test.mp3")) == AudioFormat.MP3
        assert AudioFormat.from_path(Path("test.wav")) == AudioFormat.WAV
        assert AudioFormat.from_path(Path("test.m4a")) == AudioFormat.M4A
        assert AudioFormat.from_path(Path("/path/to/file.flac")) == AudioFormat.FLAC

    def test_from_path_case_insensitive(self) -> None:
        """Test format extraction is case-insensitive."""
        assert AudioFormat.from_path(Path("test.MP3")) == AudioFormat.MP3
        assert AudioFormat.from_path(Path("test.WAV")) == AudioFormat.WAV

    def test_from_path_invalid_format(self) -> None:
        """Test invalid format raises error."""
        with pytest.raises(ValueError, match="Unsupported audio format"):
            AudioFormat.from_path(Path("test.txt"))


class TestTranscriptionSegment:
    """Tests for TranscriptionSegment."""

    def test_create_valid_segment(self) -> None:
        """Test creating valid segment."""
        segment = TranscriptionSegment(
            text="Test text",
            start_time=0.0,
            end_time=5.0,
            confidence=0.95,
        )
        assert segment.text == "Test text"
        assert segment.duration == 5.0

    def test_segment_invalid_times(self) -> None:
        """Test segment with invalid times."""
        with pytest.raises(ValueError, match="start_time must be non-negative"):
            TranscriptionSegment(text="Test", start_time=-1.0, end_time=5.0)

        with pytest.raises(ValueError, match="end_time must be greater than start_time"):
            TranscriptionSegment(text="Test", start_time=5.0, end_time=5.0)

    def test_segment_invalid_confidence(self) -> None:
        """Test segment with invalid confidence."""
        with pytest.raises(ValueError, match="confidence must be between"):
            TranscriptionSegment(text="Test", start_time=0.0, end_time=5.0, confidence=1.5)


class TestAudioMetadata:
    """Tests for AudioMetadata."""

    def test_create_valid_metadata(self) -> None:
        """Test creating valid metadata."""
        metadata = AudioMetadata(
            file_path=Path("/test/audio.mp3"),
            format=AudioFormat.MP3,
            duration_seconds=120.5,
            sample_rate=44100,
            file_size_bytes=1024000,
            created_at=datetime.now(),
            language="es",
        )
        assert metadata.file_size_mb == pytest.approx(0.976, rel=0.01)

    def test_metadata_invalid_values(self) -> None:
        """Test metadata with invalid values."""
        with pytest.raises(ValueError, match="duration_seconds must be non-negative"):
            AudioMetadata(
                file_path=Path("/test/audio.mp3"),
                format=AudioFormat.MP3,
                duration_seconds=-1.0,
                sample_rate=44100,
                file_size_bytes=1024000,
                created_at=datetime.now(),
            )


class TestPatientInfo:
    """Tests for PatientInfo."""

    def test_create_valid_patient_info(self) -> None:
        """Test creating valid patient info."""
        patient = PatientInfo(
            name="Dora",
            species=Species.CANINE,
            breed="Beagle",
            age="5 años",
            sex=Sex.FEMALE,
            owner_name="Cristian Muñoz",
            exam_date=date(2025, 5, 27),
        )
        assert patient.name == "Dora"
        assert patient.formatted_exam_date == "27/05/25"

    def test_patient_info_to_dict(self) -> None:
        """Test converting patient info to dictionary."""
        patient = PatientInfo(
            name="Dora",
            species=Species.CANINE,
            breed="Beagle",
            age="5 años",
            sex=Sex.FEMALE,
            owner_name="Cristian Muñoz",
            exam_date=date(2025, 5, 27),
        )
        data = patient.to_dict()
        assert data["nombre"] == "Dora"
        assert data["especie"] == "Canino"
        assert data["raza"] == "Beagle"

    def test_patient_info_future_exam_date(self) -> None:
        """Test patient info with future exam date."""
        from datetime import timedelta

        future_date = date.today() + timedelta(days=1)
        with pytest.raises(ValueError, match="Exam date cannot be in the future"):
            PatientInfo(
                name="Test",
                species=Species.CANINE,
                breed="Test",
                age="1 año",
                sex=Sex.MALE,
                owner_name="Test Owner",
                exam_date=future_date,
            )


class TestReportSection:
    """Tests for ReportSection."""

    def test_create_valid_section(self) -> None:
        """Test creating valid section."""
        section = ReportSection(
            name="Vejiga",
            content="Normal",
            section_type=SectionType.ORGAN,
            order=0,
        )
        assert section.name == "Vejiga"
        assert not section.is_empty

    def test_section_comparison(self) -> None:
        """Test section comparison for sorting."""
        section1 = ReportSection(name="A", content="Test", order=1)
        section2 = ReportSection(name="B", content="Test", order=2)
        assert section1 < section2

    def test_create_standard_section(self) -> None:
        """Test creating standard section."""
        section = create_standard_section("Vejiga", "Test content")
        assert section.name == "Vejiga"
        assert section.content == "Test content"
        assert section.order == 0  # First in list

    def test_create_invalid_standard_section(self) -> None:
        """Test creating invalid standard section."""
        with pytest.raises(ValueError, match="not a standard ecographic abdomen section"):
            create_standard_section("Invalid Section", "Content")
