"""
reports.py
----------
Generates downloadable PDF reports (Weekly, Monthly, Yearly) for
the Household Waste Collection Tracker, using reportlab.

A report includes:
  - Title and report type
  - Date range covered
  - Summary statistics (totals by status, gender, total weight)
  - A table of the matching records
  - The date and time the report was generated

This module only builds PDFs from data it is given. It does not
fetch from the database directly -- the GUI/calling code fetches
records via database.py, filters them with logic.py, and passes
the result here.
"""

import os
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
)
from reportlab.lib.styles import getSampleStyleSheet

import logic

REPORTS_FOLDER = os.path.join(os.path.dirname(__file__), "data", "reports")


def _ensure_reports_folder():
    """Creates the reports output folder if it does not exist yet."""
    os.makedirs(REPORTS_FOLDER, exist_ok=True)


def _build_summary_lines(records):
    """
    Returns a list of plain-text summary strings describing the
    given records: total count, total weight, and breakdowns by
    status and gender. Used inside the PDF and could also be reused
    for an on-screen summary if needed later.
    """
    status_counts = logic.count_by_field(records, "status")
    gender_counts = logic.count_by_field(records, "gender")
    total_weight = logic.total_weight_collected(records)

    lines = [
        f"Total Records: {len(records)}",
        f"Total Waste Collected: {total_weight} kg",
        "Status Breakdown: " + ", ".join(
            f"{key}={value}" for key, value in status_counts.items()
        ),
        "Gender Breakdown: " + ", ".join(
            f"{key}={value}" for key, value in gender_counts.items()
        ),
    ]
    return lines


def generate_pdf_report(report_type, records, output_path=None):
    """
    Builds a PDF report for the given report_type ("Weekly",
    "Monthly", or "Yearly") using only the supplied `records`
    (already filtered to the correct date range by the caller).

    Returns the full file path of the generated PDF.
    """
    _ensure_reports_folder()

    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{report_type}_Report_{timestamp}.pdf"
        output_path = os.path.join(REPORTS_FOLDER, filename)

    start_date, end_date = logic.get_date_range_for_report(report_type)

    document = SimpleDocTemplate(output_path, pagesize=A4,
                                  topMargin=2 * cm, bottomMargin=2 * cm)
    styles = getSampleStyleSheet()
    story = []

    # ---- Title ----
    story.append(Paragraph(
        f"Household Waste Collection Tracker - {report_type} Report",
        styles["Title"]
    ))
    story.append(Spacer(1, 0.3 * cm))

    # ---- Date range + generated timestamp ----
    story.append(Paragraph(
        f"Date Range: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
        styles["Normal"]
    ))
    story.append(Paragraph(
        f"Generated On: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        styles["Normal"]
    ))
    story.append(Spacer(1, 0.5 * cm))

    # ---- Summary statistics ----
    story.append(Paragraph("Summary Statistics", styles["Heading2"]))
    for line in _build_summary_lines(records):
        story.append(Paragraph(line, styles["Normal"]))
    story.append(Spacer(1, 0.5 * cm))

    # ---- Records table ----
    story.append(Paragraph("Records", styles["Heading2"]))
    table_header = ["ID", "Name", "Gender", "Zone", "Waste Type",
                     "Weight (kg)", "Status", "Created"]
    table_data = [table_header]

    for record in records:
        table_data.append([
            str(record["id"]),
            record["full_name"],
            record["gender"],
            record["zone"],
            record["waste_type"],
            str(record["weight_kg"]),
            record["status"],
            record["created_date"],
        ])

    if len(table_data) == 1:
        story.append(Paragraph("No records found in this date range.", styles["Normal"]))
    else:
        records_table = Table(table_data, repeatRows=1)
        records_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2e7d32")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        story.append(records_table)

    document.build(story)
    return output_path
