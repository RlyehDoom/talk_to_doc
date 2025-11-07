"""Medical report endpoints."""

import uuid
from datetime import datetime, date
from pathlib import Path
from typing import Optional

import structlog
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi.responses import FileResponse

from src.application.use_cases.export_report_to_docx import ExportReportToDocxUseCase
from src.application.use_cases.generate_medical_report import GenerateMedicalReportUseCase
from src.domain.entities.medical_report import MedicalReport, ReportType
from src.domain.entities.transcription import Transcription
from src.domain.exceptions import (
    EntityNotFoundError,
    ReportGenerationError,
    ValidationError,
)
from src.domain.value_objects.patient_info import PatientInfo
from src.domain.value_objects.report_section import create_standard_section

from ..config import api_settings
from ..dependencies import (
    get_export_report_use_case,
    get_generate_report_use_case,
    get_report_repository,
    get_transcription_repository,
)
from ..models import (
    DownloadResponse,
    GenerateReportRequest,
    ListResponse,
    MedicalReportResponse,
    PatientInfoResponse,
    ReportSection,
)

router = APIRouter(prefix="/reports", tags=["reports"])
logger = structlog.get_logger()


def convert_report_to_response(report: MedicalReport, force_complete: bool = False) -> MedicalReportResponse:
    """Convert domain report entity to API response.

    Args:
        report: Domain medical report entity

    Returns:
        API response model
    """
    # Generate markdown representation
    markdown_parts = [
        f"# {report.report_type.value}",
        "",
        "## Información del Paciente",
        f"- **Paciente:** {report.patient_info.name}",
        f"- **Especie:** {report.patient_info.species}",
        f"- **Raza:** {report.patient_info.breed}",
        f"- **Edad:** {report.patient_info.age}",
        f"- **Sexo:** {report.patient_info.sex}",
        f"- **Propietario:** {report.patient_info.owner_name}",
        f"- **Fecha de Examen:** {report.patient_info.exam_date}",
        f"- **Médico Solicitante:** {report.patient_info.requesting_doctor}",
        f"- **Historia Clínica:** {report.patient_info.clinical_history}",
        "",
        "## Hallazgos",
        "",
    ]

    # Add sections
    for section in sorted(report.sections, key=lambda s: s.order):
        if section.content:  # Only add sections with content
            markdown_parts.append(f"### {section.name}")
            markdown_parts.append(section.content)
            markdown_parts.append("")

    # Add conclusions
    if report.conclusions:
        markdown_parts.append("## Conclusiones")
        markdown_parts.append("")
        markdown_parts.append(report.conclusions)
        markdown_parts.append("")

    markdown = "\n".join(markdown_parts)

    return MedicalReportResponse(
        id=report.id,
        report_type=report.report_type.value,
        patient_info=PatientInfoResponse(
            name=report.patient_info.name,
            species=report.patient_info.species,
            breed=report.patient_info.breed,
            age=report.patient_info.age,
            sex=report.patient_info.sex,
            owner_name=report.patient_info.owner_name,
            exam_date=report.patient_info.exam_date.isoformat() if hasattr(report.patient_info.exam_date, 'isoformat') else str(report.patient_info.exam_date),
            requesting_doctor=report.patient_info.requesting_doctor,
            clinical_history=report.patient_info.clinical_history,
        ),
        sections=[
            ReportSection(
                name=section.name,
                content=section.content,
                order=section.order,
            )
            for section in sorted(report.sections, key=lambda s: s.order)
        ],
        conclusions=report.conclusions or "",
        is_complete=True if force_complete else report.is_complete,
        missing_sections=[] if force_complete else report.get_missing_sections(),
        created_at=report.created_at.isoformat() if hasattr(report.created_at, 'isoformat') else str(report.created_at),
        markdown=markdown,
    )


@router.post("", response_model=MedicalReportResponse, status_code=status.HTTP_201_CREATED)
async def generate_report(
    request: GenerateReportRequest,
    use_case: GenerateMedicalReportUseCase = Depends(get_generate_report_use_case),
    transcription_repo=Depends(get_transcription_repository),
    report_repository=Depends(get_report_repository),
) -> MedicalReportResponse:
    """Generate a medical report from transcription.

    This endpoint creates a structured medical report by analyzing
    the transcription text and extracting relevant medical information.

    Args:
        request: Report generation parameters
        use_case: Report generation use case dependency
        transcription_repo: Transcription repository dependency

    Returns:
        Generated medical report

    Raises:
        HTTPException: If generation fails
    """
    log = logger.bind(
        patient_name=request.patient_name,
        report_type=request.report_type.value,
    )

    log.info("Received report generation request")

    try:
        # Parse exam_date from string (YYYY-MM-DD) to date object
        exam_date = datetime.strptime(request.exam_date, "%Y-%m-%d").date()

        # Create patient info value object
        patient_info = PatientInfo(
            name=request.patient_name,
            species=request.species.value,
            breed=request.breed,
            age=request.age,
            sex=request.sex.value,
            owner_name=request.owner_name,
            exam_date=exam_date,
            requesting_doctor=request.requesting_doctor,
            clinical_history=request.clinical_history,
        )

        # Convert report type enum
        report_type = ReportType(request.report_type.value)

        # If sections are provided (user-edited), create report directly
        if request.sections:
            log.debug("Creating report with user-provided sections")

            # Create ONLY the sections provided by the user
            sections = []
            for section_data in request.sections:
                section = create_standard_section(
                    name=section_data["name"],
                    content=section_data["content"]
                )
                sections.append(section)

            # Create report directly
            report = MedicalReport(
                report_type=report_type,
                patient_info=patient_info,
                sections=sections,
                conclusions=request.conclusions or "",  # Use user-provided conclusions
            )

            # Save report
            await report_repository.save(report)

            log.info(
                "Report created successfully from user sections",
                report_id=str(report.id),
                sections_count=len(sections),
            )

            # Convert to response and mark as complete (user provided all needed sections)
            return convert_report_to_response(report, force_complete=True)

        # Generate report based on transcription source
        if request.transcription_id:
            log.debug("Generating report from transcription ID")
            report = await use_case.execute_from_transcription_id(
                transcription_id=request.transcription_id,
                patient_info=patient_info,
                report_type=report_type,
                save_result=True,
            )
        elif request.transcription_text:
            log.debug("Generating report from transcription text")
            # Create a temporary transcription entity
            temp_transcription = Transcription(
                full_text=request.transcription_text,
                language="es",
                audio_metadata=None,  # No audio metadata for text-only transcriptions
                segments=[],
            )

            report = await use_case.execute_from_transcription(
                transcription=temp_transcription,
                patient_info=patient_info,
                report_type=report_type,
                save_result=True,
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Either transcription_id or transcription_text must be provided",
            )

        log.info(
            "Report generated successfully",
            report_id=str(report.id),
            is_complete=report.is_complete,
        )

        return convert_report_to_response(report)

    except ValidationError as e:
        log.error("Validation error during report generation", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except EntityNotFoundError as e:
        log.error("Entity not found", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except ReportGenerationError as e:
        log.error("Report generation error", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Report generation failed: {str(e)}",
        )
    except Exception as e:
        log.error("Unexpected error during report generation", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during report generation",
        )


@router.get("/{report_id}", response_model=MedicalReportResponse)
async def get_report(
    report_id: uuid.UUID,
    repository=Depends(get_report_repository),
) -> MedicalReportResponse:
    """Get a specific medical report by ID.

    Args:
        report_id: ID of the report
        repository: Report repository dependency

    Returns:
        Medical report data

    Raises:
        HTTPException: If report not found
    """
    log = logger.bind(report_id=str(report_id))
    log.debug("Retrieving report")

    report = await repository.get_by_id(report_id)
    if not report:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report not found: {report_id}",
        )

    return convert_report_to_response(report)


@router.get("", response_model=ListResponse)
async def list_reports(
    limit: int = 10,
    offset: int = 0,
    repository=Depends(get_report_repository),
) -> ListResponse:
    """List all medical reports with pagination.

    Args:
        limit: Maximum number of items to return
        offset: Number of items to skip
        repository: Report repository dependency

    Returns:
        Paginated list of reports
    """
    log = logger.bind(limit=limit, offset=offset)
    log.debug("Listing reports")

    reports = await repository.list(limit=limit, offset=offset)
    total = await repository.count()

    items = [
        {
            "id": str(r.id),
            "patient_name": r.patient_info.name,
            "report_type": r.report_type.value,
            "exam_date": r.patient_info.exam_date,
            "is_complete": r.is_complete,
            "created_at": r.created_at.isoformat(),
        }
        for r in reports
    ]

    return ListResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
    )


@router.get("/{report_id}/download")
async def download_report(
    report_id: uuid.UUID,
    use_case: ExportReportToDocxUseCase = Depends(get_export_report_use_case),
    repository=Depends(get_report_repository),
) -> FileResponse:
    """Download a medical report as DOCX file.

    Args:
        report_id: ID of the report to download
        use_case: Export use case dependency
        repository: Report repository dependency

    Returns:
        DOCX file response

    Raises:
        HTTPException: If export fails
    """
    log = logger.bind(report_id=str(report_id))
    log.info("Received report download request")

    try:
        # Get report to generate filename
        report = await repository.get_by_id(report_id)
        if not report:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Report not found: {report_id}",
            )

        # Generate filename
        safe_patient_name = "".join(
            c for c in report.patient_info.name if c.isalnum() or c in (" ", "-", "_")
        ).strip()
        filename = f"Informe_{safe_patient_name}_{report.patient_info.exam_date}.docx"

        # Create temporary output path
        output_path = api_settings.upload_dir / f"report_{report_id}.docx"

        # Export report
        result_path = await use_case.execute(
            report_id=report_id,
            output_path=output_path,
            overwrite=True,
        )

        log.info("Report exported successfully", filename=filename)

        return FileResponse(
            path=result_path,
            filename=filename,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        )

    except EntityNotFoundError as e:
        log.error("Entity not found", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e),
        )
    except Exception as e:
        log.error("Unexpected error during report export", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred during report export",
        )


@router.delete("/{report_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_report(
    report_id: uuid.UUID,
    repository=Depends(get_report_repository),
) -> None:
    """Delete a medical report.

    Args:
        report_id: ID of the report to delete
        repository: Report repository dependency

    Raises:
        HTTPException: If report not found
    """
    log = logger.bind(report_id=str(report_id))
    log.info("Deleting report")

    success = await repository.delete(report_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Report not found: {report_id}",
        )

    log.info("Report deleted successfully")
