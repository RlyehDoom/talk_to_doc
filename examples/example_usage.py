"""Example usage of the Medical Transcription system.

This script demonstrates how to use the system programmatically
without the MCP server interface.
"""

import asyncio
from datetime import date
from pathlib import Path

from src.application.use_cases import (
    TranscribeAudioUseCase,
    GenerateMedicalReportUseCase,
    ExportReportToDocxUseCase,
)
from src.domain.entities.medical_report import ReportType
from src.domain.value_objects.patient_info import PatientInfo, Species, Sex
from src.infrastructure.config import settings
from src.infrastructure.logging_config import configure_logging
from src.infrastructure.transcription import WhisperTranscriptionService
from src.infrastructure.document_processing import DocxReportService
from src.infrastructure.repositories import (
    InMemoryTranscriptionRepository,
    InMemoryReportRepository,
)


async def main() -> None:
    """Run example workflow."""
    # Configure logging
    configure_logging()
    print("Medical Transcription System - Example Usage\n")

    # Initialize dependencies
    print("Initializing services...")
    transcription_repo = InMemoryTranscriptionRepository()
    report_repo = InMemoryReportRepository()

    transcription_service = WhisperTranscriptionService(
        model_size="tiny",  # Use tiny model for faster demo
        device="cpu",
    )
    report_service = DocxReportService()

    # Initialize use cases
    transcribe_use_case = TranscribeAudioUseCase(
        transcription_service,
        transcription_repo,
    )
    generate_report_use_case = GenerateMedicalReportUseCase(
        report_service,
        report_repo,
        transcription_repo,
    )
    export_report_use_case = ExportReportToDocxUseCase(report_repo)

    # Example 1: Transcribe audio
    print("\n=== Example 1: Audio Transcription ===")
    audio_path = Path("path/to/your/audio.mp3")

    if audio_path.exists():
        print(f"Transcribing: {audio_path}")
        transcription = await transcribe_use_case.execute(
            audio_path=audio_path,
            language="es",
            detect_language=False,
        )
        print(f"✓ Transcription completed!")
        print(f"  ID: {transcription.id}")
        print(f"  Language: {transcription.language}")
        print(f"  Duration: {transcription.duration_seconds:.1f}s")
        print(f"  Word count: {transcription.word_count}")
        print(f"  Processing time: {transcription.processing_time_seconds:.1f}s")
        print(f"  Text preview: {transcription.full_text[:100]}...")
    else:
        print(f"⚠ Audio file not found: {audio_path}")
        print("Using example transcription text instead...\n")

        # Create example transcription for demonstration
        from src.domain.entities.transcription import Transcription

        transcription = Transcription(
            full_text=(
                "Vejiga: semipletórica, de contenido anecoico, sin material particulado y pared normal. "
                "Hígado: tamaño normal, bordes lisos y aguzados, parénquima homogéneo con ecotextura granular gruesa. "
                "Riñón izquierdo: tamaño y forma normal, ecogenicidad cortical conservada. "
                "Riñón derecho: tamaño y forma normal, ecogenicidad cortical conservada. "
                "Conclusiones: estudio ecográfico abdominal sin alteraciones significativas."
            ),
            language="es",
        )
        await transcription_repo.save(transcription)
        print(f"✓ Example transcription created: {transcription.id}")

    # Example 2: Generate medical report
    print("\n=== Example 2: Medical Report Generation ===")

    patient_info = PatientInfo(
        name="Max",
        species=Species.CANINE,
        breed="Golden Retriever",
        age="3 años",
        sex=Sex.MALE,
        owner_name="Juan Pérez",
        exam_date=date.today(),
        requesting_doctor="Dr. García",
        clinical_history="Control de rutina.",
    )

    print(f"Generating report for patient: {patient_info.name}")
    report = await generate_report_use_case.execute_from_transcription(
        transcription=transcription,
        patient_info=patient_info,
        report_type=ReportType.ECOGRAFIA_ABDOMINAL,
    )

    print(f"✓ Report generated!")
    print(f"  ID: {report.id}")
    print(f"  Patient: {report.patient_info.name if report.patient_info else 'N/A'}")
    print(f"  Type: {report.report_type.value}")
    print(f"  Sections filled: {sum(1 for s in report.sections if not s.is_empty)}/{len(report.sections)}")
    print(f"  Complete: {'Yes' if report.is_complete else 'No'}")

    if report.get_missing_sections():
        print(f"  Missing sections: {', '.join(report.get_missing_sections())}")

    # Example 3: Export to DOCX
    print("\n=== Example 3: Export to Word Document ===")

    output_path = Path("output") / f"report_{patient_info.name}_{date.today().isoformat()}.docx"
    output_path.parent.mkdir(exist_ok=True)

    print(f"Exporting report to: {output_path}")
    result_path = await export_report_use_case.execute(
        report_id=report.id,
        output_path=output_path,
        overwrite=True,
    )

    print(f"✓ Report exported successfully!")
    print(f"  File: {result_path}")
    print(f"  Size: {result_path.stat().st_size / 1024:.1f} KB")

    # Example 4: List all transcriptions and reports
    print("\n=== Example 4: List All Records ===")

    transcriptions = await transcription_repo.list_all(limit=10)
    print(f"Total transcriptions: {len(transcriptions)}")
    for t in transcriptions:
        print(f"  - {t.id}: {t.word_count} words, {t.language}")

    reports = await report_repo.list_all(limit=10)
    print(f"\nTotal reports: {len(reports)}")
    for r in reports:
        patient_name = r.patient_info.name if r.patient_info else "N/A"
        print(f"  - {r.id}: {patient_name} ({r.report_type.value})")

    print("\n✓ All examples completed successfully!")


if __name__ == "__main__":
    asyncio.run(main())
