"""Transcription entity."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional, Dict, Any
from uuid import UUID, uuid4

from ..value_objects.audio_metadata import AudioMetadata, TranscriptionSegment


@dataclass
class Transcription:
    """Audio transcription entity.

    This entity represents a complete audio transcription with metadata,
    segments, and processing information.

    Attributes:
        id: Unique identifier
        audio_metadata: Metadata about the source audio
        full_text: Complete transcribed text
        segments: List of transcription segments with timestamps
        language: Detected or specified language
        processing_time_seconds: Time taken to process
        created_at: Timestamp of transcription creation
        model_version: Version of the transcription model used
    """

    id: UUID = field(default_factory=uuid4)
    audio_metadata: Optional[AudioMetadata] = None
    full_text: str = ""
    segments: list[TranscriptionSegment] = field(default_factory=list)
    language: str = "es"
    processing_time_seconds: float = 0.0
    created_at: datetime = field(default_factory=datetime.now)
    model_version: str = "whisper-base"
    metadata: Optional[Dict[str, Any]] = None

    def __post_init__(self) -> None:
        """Validate transcription data."""
        if self.processing_time_seconds < 0:
            raise ValueError("processing_time_seconds must be non-negative")

    @property
    def duration_seconds(self) -> float:
        """Get total duration from segments."""
        if not self.segments:
            return 0.0
        return max(segment.end_time for segment in self.segments)

    @property
    def word_count(self) -> int:
        """Get word count of transcription."""
        return len(self.full_text.split())

    @property
    def average_confidence(self) -> float:
        """Get average confidence across all segments."""
        if not self.segments:
            return 0.0
        return sum(segment.confidence for segment in self.segments) / len(self.segments)

    def add_segment(self, segment: TranscriptionSegment) -> None:
        """Add a transcription segment.

        Args:
            segment: Segment to add

        Raises:
            ValueError: If segment overlaps with existing segments
        """
        # Check for overlaps
        for existing_segment in self.segments:
            if self._segments_overlap(segment, existing_segment):
                raise ValueError(
                    f"Segment overlaps with existing segment: "
                    f"{segment.start_time}-{segment.end_time} overlaps with "
                    f"{existing_segment.start_time}-{existing_segment.end_time}"
                )

        self.segments.append(segment)
        self.segments.sort(key=lambda s: s.start_time)
        self._rebuild_full_text()

    def _segments_overlap(self, seg1: TranscriptionSegment, seg2: TranscriptionSegment) -> bool:
        """Check if two segments overlap."""
        return not (seg1.end_time <= seg2.start_time or seg2.end_time <= seg1.start_time)

    def _rebuild_full_text(self) -> None:
        """Rebuild full text from segments."""
        self.full_text = " ".join(segment.text for segment in self.segments)

    def get_text_by_time_range(self, start_time: float, end_time: float) -> str:
        """Get transcribed text for a specific time range.

        Args:
            start_time: Start time in seconds
            end_time: End time in seconds

        Returns:
            Concatenated text from segments in the time range
        """
        relevant_segments = [
            segment
            for segment in self.segments
            if segment.start_time >= start_time and segment.end_time <= end_time
        ]
        return " ".join(segment.text for segment in relevant_segments)

    def to_dict(self) -> dict:
        """Convert to dictionary representation.

        Returns:
            Dictionary with transcription data
        """
        return {
            "id": str(self.id),
            "full_text": self.full_text,
            "language": self.language,
            "word_count": self.word_count,
            "duration_seconds": self.duration_seconds,
            "average_confidence": self.average_confidence,
            "processing_time_seconds": self.processing_time_seconds,
            "model_version": self.model_version,
            "created_at": self.created_at.isoformat(),
            "segments_count": len(self.segments),
            "metadata": self.metadata,
        }
