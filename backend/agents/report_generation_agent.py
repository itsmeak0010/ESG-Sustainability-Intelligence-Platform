
from datetime import datetime


def generate_esg_report(
    document_name,
    question,
    document_extraction,
    esg_mapping,
    rag_retrieval,
    calculations,
    verification,
    compliance,
    web_search=None,
    web_scraping=None
):
    """
    Report Generation Agent.

    Consolidates all ESG agent outputs
    into one structured ESG report.
    """

    if not document_name:
        raise ValueError("Document name is required.")

    if not question:
        raise ValueError("ESG question is required.")

    category_summary = esg_mapping.get(
        "category_summary", {}
    )

    report = {
        "report_title": "ESG Sustainability Intelligence Report",

        "generated_at": datetime.now().isoformat(),

        "document": document_name,

        "executive_summary": {
            "question": question,
            "total_pages": document_extraction.get(
                "total_pages", 0
            ),
            "mapped_pages": esg_mapping.get(
                "total_mapped_pages", 0
            ),
            "environmental_pages": category_summary.get(
                "Environmental", 0
            ),
            "social_pages": category_summary.get(
                "Social", 0
            ),
            "governance_pages": category_summary.get(
                "Governance", 0
            ),
            "retrieved_evidence": rag_retrieval.get(
                "retrieved_count", 0
            ),
            "extracted_values": calculations.get(
                "total_values_found", 0
            ),
            "verified_values": verification.get(
                "verified_count", 0
            ),
            "compliance_status": compliance.get(
                "status", "unavailable"
            )
        },

        "esg_mapping": esg_mapping,

        "rag_evidence": rag_retrieval,

        "numerical_calculations": calculations,

        "verification_results": verification,

        "compliance_results": compliance,

        "external_web_research": web_search or {},

        "web_scraping_results": web_scraping or {},

        "disclaimer": (
            "This report is an automated preliminary ESG "
            "analysis and is not a legal certification."
        )
    }

    return {
        "status": "success",
        "message": "ESG report generated successfully.",
        "report": report
    }
