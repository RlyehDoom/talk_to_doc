"""MCP Server implementation for medical transcription and reporting."""

import asyncio
from datetime import date
from pathlib import Path
from typing import Any, Optional
from uuid import UUID

import structlog
from mcp.server import Server
from mcp.types import (
    Tool,
    TextContent,
    ImageContent,
    EmbeddedResource,
    Resource,
)

from ..application.use_cases import (
    TranscribeAudioUseCase,
    GenerateMedicalReportUseCase,
    ExportReportToDocxUseCase,
)
from ..domain.entities.medical_report import ReportType
from ..domain.value_objects.patient_info import PatientInfo, Species, Sex
from ..infrastructure.config import settings
from ..infrastructure.logging_config import configure_logging, get_logger
from ..infrastructure.transcription import WhisperTranscriptionService
from ..infrastructure.document_processing import DocxReportService
from ..infrastructure.repositories import (
    InMemoryTranscriptionRepository,
    InMemoryReportRepository,
)

logger = get_logger(__name__)


class MedicalTranscriptionServer:
    """MCP Server for medical audio transcription and report generation.

    This server exposes tools for:
    - Transcribing medical audio files
    - Generating medical reports from transcriptions
    - Exporting reports to Word documents

    Attributes:
        server: MCP server instance
        transcribe_use_case: Use case for audio transcription
        generate_report_use_case: Use case for report generation
        export_report_use_case: Use case for report export
    """

    def __init__(self) -> None:
        """Initialize MCP server with all dependencies."""
        # Configure logging
        configure_logging()
        logger.info("Initializing Medical Transcription MCP Server")

        # Ensure directories exist
        settings.ensure_directories()

        # Initialize server
        self.server = Server(settings.mcp_server_name)

        # Initialize repositories
        self.transcription_repo = InMemoryTranscriptionRepository()
        self.report_repo = InMemoryReportRepository()

        # Initialize services
        self.transcription_service = WhisperTranscriptionService()
        self.report_service = DocxReportService()

        # Initialize use cases
        self.transcribe_use_case = TranscribeAudioUseCase(
            self.transcription_service,
            self.transcription_repo,
        )
        self.generate_report_use_case = GenerateMedicalReportUseCase(
            self.report_service,
            self.report_repo,
            self.transcription_repo,
        )
        self.export_report_use_case = ExportReportToDocxUseCase(
            self.report_repo,
        )

        # Register handlers
        self._register_handlers()

        logger.info("MCP Server initialized successfully")

    def _register_handlers(self) -> None:
        """Register MCP protocol handlers."""

        @self.server.list_tools()
        async def list_tools() -> list[Tool]:
            """List available tools."""
            return [
                Tool(
                    name="transcribe_audio",
                    description=(
                        "Transcribe medical audio file to text using OpenAI Whisper. "
                        "Supports multiple audio formats (mp3, wav, m4a, flac, ogg). "
                        "Returns transcription with timestamps and metadata."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "audio_path": {
                                "type": "string",
                                "description": "Absolute path to the audio file to transcribe",
                            },
                            "language": {
                                "type": "string",
                                "description": "Language code (ISO 639-1), e.g., 'es' for Spanish, 'en' for English",
                                "default": "es",
                            },
                            "detect_language": {
                                "type": "boolean",
                                "description": "Auto-detect language instead of using specified language",
                                "default": False,
                            },
                        },
                        "required": ["audio_path"],
                    },
                ),
                Tool(
                    name="generate_medical_report",
                    description=(
                        "Generate a structured medical report from a transcription. "
                        "Extracts organ/system descriptions and fills report template. "
                        "Requires patient information and transcription ID or text."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "transcription_id": {
                                "type": "string",
                                "description": "UUID of existing transcription to use",
                            },
                            "transcription_text": {
                                "type": "string",
                                "description": "Raw transcription text (alternative to transcription_id)",
                            },
                            "patient_name": {
                                "type": "string",
                                "description": "Patient name",
                            },
                            "species": {
                                "type": "string",
                                "description": "Species: Canino, Felino, Equino, Bovino, Otro",
                                "enum": ["Canino", "Felino", "Equino", "Bovino", "Otro"],
                            },
                            "breed": {
                                "type": "string",
                                "description": "Breed/race",
                            },
                            "age": {
                                "type": "string",
                                "description": "Age (e.g., '5 años', '3 meses')",
                            },
                            "sex": {
                                "type": "string",
                                "description": "Sex: Macho, Hembra, Macho Castrado, Hembra Castrada",
                                "enum": ["Macho", "Hembra", "Macho Castrado", "Hembra Castrada"],
                            },
                            "owner_name": {
                                "type": "string",
                                "description": "Owner/proprietor name",
                            },
                            "exam_date": {
                                "type": "string",
                                "description": "Exam date in YYYY-MM-DD format",
                            },
                            "requesting_doctor": {
                                "type": "string",
                                "description": "Doctor who requested the exam",
                                "default": "CO",
                            },
                            "clinical_history": {
                                "type": "string",
                                "description": "Clinical background/history",
                                "default": "General.",
                            },
                            "report_type": {
                                "type": "string",
                                "description": "Type of medical report",
                                "enum": [
                                    "Ecografía Abdominal",
                                    "Ecografía Cardíaca",
                                    "Radiografía Tórax",
                                    "Análisis de Sangre",
                                    "Otro",
                                ],
                                "default": "Ecografía Abdominal",
                            },
                        },
                        "required": [
                            "patient_name",
                            "species",
                            "breed",
                            "age",
                            "sex",
                            "owner_name",
                            "exam_date",
                        ],
                    },
                ),
                Tool(
                    name="export_report_to_docx",
                    description=(
                        "Export a generated medical report to a Word document (.docx). "
                        "Creates a formatted document matching the standard template."
                    ),
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "report_id": {
                                "type": "string",
                                "description": "UUID of the report to export",
                            },
                            "output_path": {
                                "type": "string",
                                "description": "Absolute path for the output .docx file",
                            },
                            "overwrite": {
                                "type": "boolean",
                                "description": "Overwrite existing file if it exists",
                                "default": False,
                            },
                        },
                        "required": ["report_id", "output_path"],
                    },
                ),
                Tool(
                    name="list_transcriptions",
                    description="List all saved transcriptions with pagination.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of results",
                                "default": 10,
                                "minimum": 1,
                                "maximum": 100,
                            },
                            "offset": {
                                "type": "integer",
                                "description": "Number of results to skip",
                                "default": 0,
                                "minimum": 0,
                            },
                        },
                    },
                ),
                Tool(
                    name="list_reports",
                    description="List all saved medical reports with pagination.",
                    inputSchema={
                        "type": "object",
                        "properties": {
                            "limit": {
                                "type": "integer",
                                "description": "Maximum number of results",
                                "default": 10,
                                "minimum": 1,
                                "maximum": 100,
                            },
                            "offset": {
                                "type": "integer",
                                "description": "Number of results to skip",
                                "default": 0,
                                "minimum": 0,
                            },
                        },
                    },
                ),
            ]

        @self.server.call_tool()
        async def call_tool(name: str, arguments: dict[str, Any]) -> list[TextContent]:
            """Handle tool calls."""
            log = logger.bind(tool=name)
            log.info("Tool called", arguments=arguments)

            try:
                if name == "transcribe_audio":
                    return await self._handle_transcribe_audio(arguments)
                elif name == "generate_medical_report":
                    return await self._handle_generate_report(arguments)
                elif name == "export_report_to_docx":
                    return await self._handle_export_report(arguments)
                elif name == "list_transcriptions":
                    return await self._handle_list_transcriptions(arguments)
                elif name == "list_reports":
                    return await self._handle_list_reports(arguments)
                else:
                    raise ValueError(f"Unknown tool: {name}")

            except Exception as e:
                log.error("Tool execution failed", error=str(e), error_type=type(e).__name__)
                return [
                    TextContent(
                        type="text",
                        text=f"Error executing {name}: {str(e)}",
                    )
                ]

    async def _handle_transcribe_audio(self, arguments: dict[str, Any]) -> list[TextContent]:
        """Handle audio transcription tool call."""
        audio_path = Path(arguments["audio_path"])
        language = arguments.get("language", "es")
        detect_language = arguments.get("detect_language", False)

        transcription = await self.transcribe_use_case.execute(
            audio_path=audio_path,
            language=language,
            detect_language=detect_language,
            save_result=True,
        )

        result = {
            "transcription_id": str(transcription.id),
            "text": transcription.full_text,
            "language": transcription.language,
            "word_count": transcription.word_count,
            "duration_seconds": transcription.duration_seconds,
            "average_confidence": transcription.average_confidence,
            "processing_time_seconds": transcription.processing_time_seconds,
            "model_version": transcription.model_version,
            "segments_count": len(transcription.segments),
        }

        return [
            TextContent(
                type="text",
                text=f"Transcription completed successfully!\n\n"
                f"Transcription ID: {result['transcription_id']}\n"
                f"Language: {result['language']}\n"
                f"Duration: {result['duration_seconds']:.1f}s\n"
                f"Word count: {result['word_count']}\n"
                f"Processing time: {result['processing_time_seconds']:.1f}s\n"
                f"Model: {result['model_version']}\n\n"
                f"Transcribed text:\n{result['text']}",
            )
        ]

    async def _handle_generate_report(self, arguments: dict[str, Any]) -> list[TextContent]:
        """Handle report generation tool call."""
        # Parse patient info
        patient_info = PatientInfo(
            name=arguments["patient_name"],
            species=Species(arguments["species"]),
            breed=arguments["breed"],
            age=arguments["age"],
            sex=Sex(arguments["sex"]),
            owner_name=arguments["owner_name"],
            exam_date=date.fromisoformat(arguments["exam_date"]),
            requesting_doctor=arguments.get("requesting_doctor", "CO"),
            clinical_history=arguments.get("clinical_history", "General."),
        )

        report_type = ReportType(arguments.get("report_type", "Ecografía Abdominal"))

        # Generate report from transcription ID or text
        if "transcription_id" in arguments:
            transcription_id = UUID(arguments["transcription_id"])
            report = await self.generate_report_use_case.execute_from_transcription_id(
                transcription_id=transcription_id,
                patient_info=patient_info,
                report_type=report_type,
                save_result=True,
            )
        elif "transcription_text" in arguments:
            # Create temporary transcription
            from ..domain.entities.transcription import Transcription

            temp_transcription = Transcription(
                full_text=arguments["transcription_text"],
                language="es",
            )
            report = await self.generate_report_use_case.execute_from_transcription(
                transcription=temp_transcription,
                patient_info=patient_info,
                report_type=report_type,
                save_result=True,
            )
        else:
            raise ValueError("Either transcription_id or transcription_text must be provided")

        # Format response
        sections_text = "\n".join(
            [f"- {s.name}: {s.content[:100]}..." if len(s.content) > 100 else f"- {s.name}: {s.content}"
             for s in report.sections if not s.is_empty]
        )

        return [
            TextContent(
                type="text",
                text=f"Medical report generated successfully!\n\n"
                f"Report ID: {str(report.id)}\n"
                f"Patient: {report.patient_info.name}\n"
                f"Report type: {report.report_type.value}\n"
                f"Sections filled: {sum(1 for s in report.sections if not s.is_empty)}/{len(report.sections)}\n"
                f"Is complete: {report.is_complete}\n\n"
                f"Sections:\n{sections_text}\n\n"
                f"Conclusions:\n{report.conclusions}\n\n"
                f"Use export_report_to_docx with report_id='{str(report.id)}' to export to Word.",
            )
        ]

    async def _handle_export_report(self, arguments: dict[str, Any]) -> list[TextContent]:
        """Handle report export tool call."""
        report_id = UUID(arguments["report_id"])
        output_path = Path(arguments["output_path"])
        overwrite = arguments.get("overwrite", False)

        result_path = await self.export_report_use_case.execute(
            report_id=report_id,
            output_path=output_path,
            overwrite=overwrite,
        )

        return [
            TextContent(
                type="text",
                text=f"Report exported successfully to:\n{str(result_path)}",
            )
        ]

    async def _handle_list_transcriptions(self, arguments: dict[str, Any]) -> list[TextContent]:
        """Handle list transcriptions tool call."""
        limit = arguments.get("limit", 10)
        offset = arguments.get("offset", 0)

        transcriptions = await self.transcription_repo.list_all(limit=limit, offset=offset)

        if not transcriptions:
            return [TextContent(type="text", text="No transcriptions found.")]

        items = []
        for t in transcriptions:
            items.append(
                f"- ID: {str(t.id)}\n"
                f"  Language: {t.language}\n"
                f"  Duration: {t.duration_seconds:.1f}s\n"
                f"  Words: {t.word_count}\n"
                f"  Created: {t.created_at.isoformat()}\n"
                f"  Text preview: {t.full_text[:100]}..."
            )

        return [
            TextContent(
                type="text",
                text=f"Found {len(transcriptions)} transcription(s):\n\n" + "\n\n".join(items),
            )
        ]

    async def _handle_list_reports(self, arguments: dict[str, Any]) -> list[TextContent]:
        """Handle list reports tool call."""
        limit = arguments.get("limit", 10)
        offset = arguments.get("offset", 0)

        reports = await self.report_repo.list_all(limit=limit, offset=offset)

        if not reports:
            return [TextContent(type="text", text="No reports found.")]

        items = []
        for r in reports:
            items.append(
                f"- ID: {str(r.id)}\n"
                f"  Patient: {r.patient_info.name if r.patient_info else 'N/A'}\n"
                f"  Type: {r.report_type.value}\n"
                f"  Complete: {r.is_complete}\n"
                f"  Date: {r.formatted_report_date}\n"
                f"  Created: {r.created_at.isoformat()}"
            )

        return [
            TextContent(
                type="text",
                text=f"Found {len(reports)} report(s):\n\n" + "\n\n".join(items),
            )
        ]

    async def run(self) -> None:
        """Run the MCP server."""
        logger.info("Starting MCP server", name=settings.mcp_server_name, version=settings.mcp_server_version)

        from mcp.server.stdio import stdio_server

        async with stdio_server() as (read_stream, write_stream):
            await self.server.run(
                read_stream,
                write_stream,
                self.server.create_initialization_options(),
            )


def main() -> None:
    """Main entry point for the MCP server."""
    server = MedicalTranscriptionServer()
    asyncio.run(server.run())


if __name__ == "__main__":
    main()
