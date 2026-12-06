
import re
from pathlib import Path
from datetime import datetime
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak
)


def clean_pdf_text(value):
    text = str(value or "")

    # Remove unwanted control characters
    text = re.sub(
        r"[\x00-\x08\x0B\x0C\x0E-\x1F]",
        "",
        text
    )

    # Replace unsupported symbols
    text = (
        text.replace("•", " - ")
        .replace("–", "-")
        .replace("—", "-")
        .replace("’", "'")
        .replace("“", '"')
        .replace("”", '"')
    )

    return escape(text).replace("\n", "<br/>")


def generate_pdf_report(report_data, output_path):
    """
    Generate a downloadable ESG PDF report.
    """

    if not report_data:
        raise ValueError("Report data is empty.")

    output_path = Path(output_path)
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    story = []

    # Title
    story.append(
        Paragraph(
            report_data.get(
                "report_title",
                "ESG Sustainability Report"
            ),
            styles["Title"]
        )
    )

    story.append(Spacer(1, 15))

    # Document information
    story.append(
        Paragraph(
            f"<b>Document:</b> "
            f"{report_data.get('document', 'N/A')}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Generated:</b> "
            f"{report_data.get('generated_at', datetime.now().isoformat())}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    # Executive summary
    story.append(
        Paragraph("Executive Summary", styles["Heading1"])
    )

    summary = report_data.get(
        "executive_summary", {}
    )

    summary_data = [
        ["Metric", "Result"],
        ["Total Pages", summary.get("total_pages", 0)],
        ["Mapped Pages", summary.get("mapped_pages", 0)],
        ["Environmental", summary.get("environmental_pages", 0)],
        ["Social", summary.get("social_pages", 0)],
        ["Governance", summary.get("governance_pages", 0)],
        ["Retrieved Evidence", summary.get("retrieved_evidence", 0)],
        ["Extracted Values", summary.get("extracted_values", 0)],
        ["Verified Values", summary.get("verified_values", 0)],
        ["Compliance Status", summary.get("compliance_status", "N/A")]
    ]

    table = Table(
        summary_data,
        colWidths=[220, 230]
    )

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "TOP")
    ]))

    story.append(table)
    story.append(Spacer(1, 20))

    # ESG mapping
    story.append(
        Paragraph("ESG Category Analysis", styles["Heading1"])
    )

    mapping = report_data.get("esg_mapping", {})
    categories = mapping.get("category_summary", {})

    for category, count in categories.items():
        story.append(
            Paragraph(
                f"<b>{category}:</b> {count} pages",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 20))

    # RAG evidence
    story.append(
        Paragraph("Retrieved Evidence", styles["Heading1"])
    )

    rag = report_data.get("rag_evidence", {})

    for item in rag.get("evidence", []):
        story.append(
            Paragraph(
                f"<b>Page {item.get('page_number', 'N/A')}</b>",
                styles["Heading3"]
            )
        )

        story.append(
            Paragraph(
                clean_pdf_text(
                    item.get("text", "")[:2000]
                ),
                styles["BodyText"]
            )
        )

        story.append(Spacer(1, 10))

    # Numerical calculations
    story.append(
        Paragraph("Numerical ESG Values", styles["Heading1"])
    )

    calculations = report_data.get(
        "numerical_calculations", {}
    )

    for item in calculations.get("extracted_values", []):
        story.append(
            Paragraph(
                f"Value: {item.get('value', 'N/A')} | "
                f"Page: {item.get('page_number', 'N/A')}",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 15))

    # Verification
    story.append(
        Paragraph("Verification Results", styles["Heading1"])
    )

    verification = report_data.get(
        "verification_results", {}
    )

    story.append(
        Paragraph(
            f"Total Checked: {verification.get('total_checked', 0)}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Verified: {verification.get('verified_count', 0)}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Unverified: {verification.get('unverified_count', 0)}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 15))

    # Compliance
    story.append(
        Paragraph("Compliance Results", styles["Heading1"])
    )

    compliance = report_data.get(
        "compliance_results", {}
    )

    story.append(
        Paragraph(
            f"Status: {compliance.get('status', 'N/A')}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"Total Issues: {compliance.get('total_issues', 0)}",
            styles["Normal"]
        )
    )

    # Disclaimer
    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            report_data.get("disclaimer", ""),
            styles["Italic"]
        )
    )

    doc.build(story)

    return {
        "status": "success",
        "message": "PDF report generated successfully.",
        "file_path": str(output_path)
    }
