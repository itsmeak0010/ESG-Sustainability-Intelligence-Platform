
from pathlib import Path

from backend.extraction.pdf_extractor import extract_pdf
from backend.agents.esg_mapping import map_esg_document
from backend.agents.rag_agent import retrieve_evidence
from backend.agents.calculation_agent import process_esg_calculations
from backend.agents.compliance_agent import check_esg_compliance
from backend.agents.verification_agent import verify_extracted_values
from backend.agents.planner_agent import create_execution_plan
from backend.agents.research_agent import research_esg_information
from backend.agents.web_search_agent import search_esg_information
from backend.agents.web_scraping_agent import (
    scrape_esg_website,
    filter_esg_content
)
from backend.agents.report_generation_agent import generate_esg_report
from backend.agents.pdf_report_agent import generate_pdf_report


def process_esg_document(file_path, question):
    """
    Main ESG Orchestrator Agent.

    Coordinates:
    1. Document Extraction
    2. ESG Mapping
    3. RAG Evidence Retrieval
    4. Numerical Calculation
    5. Verification
    6. Web Search
    7. Web Scraping
    """

    if not Path(file_path).is_file():
        raise FileNotFoundError("ESG PDF file not found.")

    if not question or not question.strip():
        raise ValueError("Please provide an ESG question.")

    # STEP 0: Create execution plan
    planner_result = create_execution_plan(question)

    # STEP 1: Extract PDF content
    extracted_data = extract_pdf(str(file_path))
    pages = extracted_data["pages"]

    # STEP 2: Map ESG categories
    mapped_results = map_esg_document(pages)

    category_summary = {
        "Environmental": 0,
        "Social": 0,
        "Governance": 0
    }

    for item in mapped_results:
        category = item["category"]

        if category in category_summary:
            category_summary[category] += 1

    # STEP 3: Retrieve supporting evidence using RAG
    rag_result = retrieve_evidence(
        str(file_path),
        question,
        top_k=5
    )

    evidence = rag_result["evidence"]
    # STEP 3.1: Research supporting ESG information
    research_result = research_esg_information(
        question,
        evidence
    )

    # STEP 4: Extract numerical ESG values
    all_extracted_values = []

    for item in evidence:
        calculation_result = process_esg_calculations(
            item["text"],
            item["page_number"]
        )

        all_extracted_values.extend(
            calculation_result["extracted_values"]
        )

    # STEP 5: Verify extracted values
    verification_result = verify_extracted_values(
        all_extracted_values,
        evidence
    )

    # STEP 6: ESG Compliance Check
    compliance_result = check_esg_compliance(
        mapped_results,
        verification_result
    )

    # STEP 7: Search external ESG information
    web_search_result = search_esg_information(
        question,
        max_results=5
    )

    # STEP 8: Scrape accessible search-result webpages
    web_scraping_results = []

    if web_search_result["status"] == "success":

        for search_item in web_search_result["results"][:3]:

            url = search_item.get("url", "")

            if not url:
                continue

            scrape_result = scrape_esg_website(url)

            if scrape_result["status"] == "success":

                relevant_content = filter_esg_content(
                    scrape_result["extracted_text"]
                )

                web_scraping_results.append({
                    "title": scrape_result["title"],
                    "url": url,
                    "total_paragraphs": scrape_result[
                        "total_paragraphs"
                    ],
                    "relevant_esg_content": relevant_content
                })

            else:
                web_scraping_results.append({
                    "url": url,
                    "status": "unavailable",
                    "message": scrape_result.get(
                        "message",
                        "Website could not be accessed."
                    )
                })

    # STEP 10: Prepare web scraping summary
    successful_scrapes = sum(
        1 for item in web_scraping_results
        if "relevant_esg_content" in item
    )

    web_scraping_summary = {
        "status": (
            "success" if successful_scrapes > 0
            else "unavailable"
        ),
        "total_websites_processed": len(
            web_scraping_results
        ),
        "successful_scrapes": successful_scrapes,
        "results": web_scraping_results
    }

    # STEP 11: Generate consolidated ESG report
    document_extraction_summary = {
        "total_pages": extracted_data["total_pages"],
        "extracted_pages": len(pages)
    }

    esg_mapping_summary = {
        "total_mapped_pages": len(
            set(
                item["page_number"]
                for item in mapped_results
            )
        ),
        "category_summary": category_summary,
        "mapped_results": mapped_results
    }

    rag_summary = {
        "question": question,
        "total_chunks": rag_result["total_chunks"],
        "retrieved_count": rag_result["retrieved_count"],
        "evidence": evidence
    }

    calculation_summary = {
        "total_values_found": len(all_extracted_values),
        "extracted_values": all_extracted_values
    }

    report_result = generate_esg_report(
        document_name=Path(file_path).name,
        question=question,
        document_extraction=document_extraction_summary,
        esg_mapping=esg_mapping_summary,
        rag_retrieval=rag_summary,
        calculations=calculation_summary,
        verification=verification_result,
        compliance=compliance_result,
        web_search=web_search_result,
        web_scraping=web_scraping_summary
    )

    # STEP 12: Generate downloadable PDF report
    report_output_path = (
        Path("data/reports")
        / f"ESG_Report_{Path(file_path).stem}.pdf"
    )

    pdf_result = generate_pdf_report(
        report_data=report_result["report"],
        output_path=report_output_path
    )

    return {
        "status": "success",
        "document": Path(file_path).name,
        "planning": planner_result,
        "research": research_result,
        "document_extraction": document_extraction_summary,
        "esg_mapping": esg_mapping_summary,
        "rag_retrieval": rag_summary,
        "calculations": calculation_summary,
        "verification": verification_result,
        "compliance": compliance_result,
        "generated_report": report_result,
        "pdf_report": pdf_result,
        "web_search": web_search_result,
        "web_scraping": web_scraping_summary
    }
