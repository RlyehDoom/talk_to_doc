"""In-memory report repository implementation."""

from pathlib import Path
from typing import Optional
from uuid import UUID

import structlog
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

from ...domain.entities.medical_report import MedicalReport, ReportType
from ...domain.exceptions import RepositoryError, EntityNotFoundError
from ...domain.repositories.report_repository import ReportRepository

logger = structlog.get_logger()


class InMemoryReportRepository(ReportRepository):
    """In-memory implementation of report repository.

    This implementation stores reports in memory and provides DOCX export.
    For production, consider using a database backend.

    Attributes:
        _storage: Dictionary storing reports by ID
    """

    def __init__(self) -> None:
        """Initialize repository with empty storage."""
        self._storage: dict[UUID, MedicalReport] = {}
        logger.info("Initialized in-memory report repository")

    async def save(self, report: MedicalReport) -> None:
        """Save a medical report.

        Args:
            report: Report to save

        Raises:
            RepositoryError: If save operation fails
        """
        try:
            self._storage[report.id] = report
            logger.debug(
                "Report saved",
                report_id=str(report.id),
                total_count=len(self._storage),
            )
        except Exception as e:
            logger.error("Failed to save report", report_id=str(report.id), error=str(e))
            raise RepositoryError(f"Failed to save report: {e}") from e

    async def get_by_id(self, report_id: UUID) -> Optional[MedicalReport]:
        """Retrieve a report by ID.

        Args:
            report_id: Unique identifier

        Returns:
            MedicalReport if found, None otherwise

        Raises:
            RepositoryError: If retrieval operation fails
        """
        try:
            report = self._storage.get(report_id)
            logger.debug("Report lookup", report_id=str(report_id), found=report is not None)
            return report
        except Exception as e:
            logger.error("Failed to retrieve report", report_id=str(report_id), error=str(e))
            raise RepositoryError(f"Failed to retrieve report: {e}") from e

    async def delete(self, report_id: UUID) -> bool:
        """Delete a report.

        Args:
            report_id: Unique identifier

        Returns:
            True if deleted, False if not found

        Raises:
            RepositoryError: If delete operation fails
        """
        try:
            if report_id in self._storage:
                del self._storage[report_id]
                logger.info(
                    "Report deleted",
                    report_id=str(report_id),
                    remaining_count=len(self._storage),
                )
                return True
            logger.debug("Report not found for deletion", report_id=str(report_id))
            return False
        except Exception as e:
            logger.error("Failed to delete report", report_id=str(report_id), error=str(e))
            raise RepositoryError(f"Failed to delete report: {e}") from e

    async def list_all(self, limit: int = 100, offset: int = 0) -> list[MedicalReport]:
        """List all reports with pagination.

        Args:
            limit: Maximum number of results
            offset: Number of results to skip

        Returns:
            List of reports

        Raises:
            RepositoryError: If list operation fails
        """
        try:
            all_reports = sorted(
                self._storage.values(),
                key=lambda r: r.created_at,
                reverse=True,
            )
            paginated = all_reports[offset : offset + limit]
            logger.debug(
                "Listed reports",
                total_count=len(self._storage),
                returned_count=len(paginated),
                limit=limit,
                offset=offset,
            )
            return paginated
        except Exception as e:
            logger.error("Failed to list reports", error=str(e))
            raise RepositoryError(f"Failed to list reports: {e}") from e

    async def find_by_patient_name(self, patient_name: str) -> list[MedicalReport]:
        """Find reports by patient name.

        Args:
            patient_name: Patient name to search

        Returns:
            List of matching reports

        Raises:
            RepositoryError: If search operation fails
        """
        try:
            matching_reports = [
                report
                for report in self._storage.values()
                if report.patient_info and patient_name.lower() in report.patient_info.name.lower()
            ]
            logger.debug(
                "Searched reports by patient name",
                patient_name=patient_name,
                matches_found=len(matching_reports),
            )
            return matching_reports
        except Exception as e:
            logger.error(
                "Failed to search reports by patient name",
                patient_name=patient_name,
                error=str(e),
            )
            raise RepositoryError(f"Failed to search reports: {e}") from e

    async def export_to_docx(self, report_id: UUID, output_path: Path) -> Path:
        """Export report to Word document.

        Args:
            report_id: Report identifier
            output_path: Destination file path

        Returns:
            Path to created document

        Raises:
            RepositoryError: If export operation fails
            EntityNotFoundError: If report not found
        """
        log = logger.bind(report_id=str(report_id), output_path=str(output_path))
        log.info("Exporting report to DOCX")

        try:
            # Get report
            report = await self.get_by_id(report_id)
            if not report:
                raise EntityNotFoundError("MedicalReport", str(report_id))

            # Create document
            doc = Document()

            # Set up styles
            style = doc.styles["Normal"]
            font = style.font
            font.name = "Arial"
            font.size = Pt(11)

            # Add title with professional styling
            title = doc.add_paragraph()
            title.alignment = WD_ALIGN_PARAGRAPH.CENTER
            title_run = title.add_run("INFORME ECOGRÁFICO")
            title_run.bold = True
            title_run.font.size = Pt(16)
            title_run.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue

            doc.add_paragraph()  # Spacing

            # Add patient information table with professional styling
            if report.patient_info:
                table = doc.add_table(rows=4, cols=11)
                table.style = "Table Grid"

                # Define colors
                header_color = (68, 114, 196)  # Professional blue for headers
                light_gray = (242, 242, 242)  # Light gray for alternating rows

                # Row 1: Name, Species, Breed
                name_header = table.cell(0, 0)
                self._set_cell_text(name_header, "Nombre:", bold=True)
                self._set_cell_background(name_header, header_color)
                for paragraph in name_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)  # White text

                self._merge_and_set(table, 0, 3, report.patient_info.name)

                species_header = table.cell(0, 5)
                self._set_cell_text(species_header, "Especie:", bold=True)
                self._set_cell_background(species_header, header_color)
                for paragraph in species_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)

                species_value = report.patient_info.species.value if hasattr(report.patient_info.species, 'value') else str(report.patient_info.species)
                self._merge_and_set(table, 0, 7, species_value)

                breed_header = table.cell(0, 9)
                self._set_cell_text(breed_header, "Raza:", bold=True)
                self._set_cell_background(breed_header, header_color)
                for paragraph in breed_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)

                self._set_cell_text(table.cell(0, 10), report.patient_info.breed)

                # Row 2: Age, Sex, Exam Date
                age_header = table.cell(1, 0)
                self._set_cell_text(age_header, "Edad:", bold=True)
                self._set_cell_background(age_header, header_color)
                for paragraph in age_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)

                self._merge_and_set(table, 1, 1, report.patient_info.age, cols=4)

                sex_header = table.cell(1, 5)
                self._set_cell_text(sex_header, "Sexo:", bold=True)
                self._set_cell_background(sex_header, header_color)
                for paragraph in sex_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)

                sex_value = report.patient_info.sex.value if hasattr(report.patient_info.sex, 'value') else str(report.patient_info.sex)
                self._merge_and_set(table, 1, 6, sex_value, cols=3)

                date_header = table.cell(1, 9)
                self._set_cell_text(date_header, "Fecha ex:", bold=True)
                self._set_cell_background(date_header, header_color)
                for paragraph in date_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)

                self._set_cell_text(table.cell(1, 10), report.patient_info.formatted_exam_date)

                # Row 3: Owner, Doctor
                owner_header = table.cell(2, 0)
                self._set_cell_text(owner_header, "Propietario:", bold=True)
                self._set_cell_background(owner_header, header_color)
                for paragraph in owner_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)

                self._merge_and_set(table, 2, 1, report.patient_info.owner_name, cols=5)

                doctor_header = table.cell(2, 6)
                self._set_cell_text(doctor_header, "Dr. Solicitante:", bold=True)
                self._set_cell_background(doctor_header, header_color)
                for paragraph in doctor_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)

                self._merge_and_set(table, 2, 7, report.patient_info.requesting_doctor, cols=4)

                # Row 4: Clinical History
                history_header = table.cell(3, 0)
                self._set_cell_text(history_header, "Antecedentes:", bold=True)
                self._set_cell_background(history_header, header_color)
                for paragraph in history_header.paragraphs:
                    for run in paragraph.runs:
                        run.font.color.rgb = RGBColor(255, 255, 255)

                self._merge_and_set(table, 3, 1, report.patient_info.clinical_history, cols=10)

            doc.add_paragraph()  # Spacing

            # Add description section with styling
            desc_heading = doc.add_paragraph()
            desc_heading_run = desc_heading.add_run("Descripción:")
            desc_heading_run.bold = True
            desc_heading_run.font.size = Pt(13)
            desc_heading_run.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue

            # Add sections
            for section in report.sections:
                if not section.is_empty:
                    para = doc.add_paragraph()
                    section_run = para.add_run(f"{section.name}: ")
                    section_run.bold = True
                    para.add_run(section.content)

            doc.add_paragraph()  # Spacing

            # Add conclusions with styling
            if report.conclusions:
                conclusions_heading = doc.add_paragraph()
                conclusions_run = conclusions_heading.add_run("Conclusiones:")
                conclusions_run.bold = True
                conclusions_run.font.size = Pt(13)
                conclusions_run.font.color.rgb = RGBColor(0, 51, 102)  # Dark blue

                conclusions_para = doc.add_paragraph(report.conclusions)

            doc.add_paragraph()  # Spacing

            # Add signature
            signature_para = doc.add_paragraph("Saluda atentamente a usted,")
            doc.add_paragraph()
            doc.add_paragraph(report.professional_name)
            doc.add_paragraph(report.professional_title)
            doc.add_paragraph()
            doc.add_paragraph(f"Fecha informe: {report.formatted_report_date}")

            # Save document
            doc.save(str(output_path))

            log.info("Report exported successfully")
            return output_path

        except EntityNotFoundError:
            raise
        except Exception as e:
            log.error("Failed to export report", error=str(e), error_type=type(e).__name__)
            raise RepositoryError(f"Failed to export report: {e}") from e

    def _set_cell_text(self, cell, text: str, bold: bool = False) -> None:
        """Set cell text with formatting."""
        cell.text = text
        if bold:
            for paragraph in cell.paragraphs:
                for run in paragraph.runs:
                    run.bold = True

    def _set_cell_background(self, cell, color_rgb: tuple) -> None:
        """Set cell background color.

        Args:
            cell: Table cell
            color_rgb: RGB color tuple (r, g, b) with values 0-255
        """
        shading_elm = OxmlElement('w:shd')
        shading_elm.set(qn('w:fill'), '{:02x}{:02x}{:02x}'.format(*color_rgb))
        cell._element.get_or_add_tcPr().append(shading_elm)

    def _merge_and_set(self, table, row: int, start_col: int, text: str, cols: int = 1) -> None:
        """Merge cells and set text."""
        if cols > 1:
            cell = table.cell(row, start_col)
            end_cell = table.cell(row, start_col + cols - 1)
            cell.merge(end_cell)
            cell.text = text
        else:
            table.cell(row, start_col).text = text
