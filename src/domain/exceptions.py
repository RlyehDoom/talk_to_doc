"""Domain exceptions."""


class DomainException(Exception):
    """Base exception for domain layer errors."""

    pass


class ValidationError(DomainException):
    """Raised when domain validation fails."""

    pass


class RepositoryError(DomainException):
    """Raised when repository operations fail."""

    pass


class EntityNotFoundError(RepositoryError):
    """Raised when requested entity is not found."""

    def __init__(self, entity_type: str, entity_id: str):
        """Initialize with entity information.

        Args:
            entity_type: Type of entity (e.g., "Transcription", "Report")
            entity_id: Entity identifier
        """
        self.entity_type = entity_type
        self.entity_id = entity_id
        super().__init__(f"{entity_type} with ID {entity_id} not found")


class DuplicateEntityError(RepositoryError):
    """Raised when attempting to create duplicate entity."""

    pass


class InvalidOperationError(DomainException):
    """Raised when an invalid operation is attempted."""

    pass


class ReportGenerationError(DomainException):
    """Raised when report generation fails."""

    pass


class TranscriptionError(DomainException):
    """Raised when transcription fails."""

    pass
