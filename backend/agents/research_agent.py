
def research_esg_information(question, evidence):
    """
    Research Agent:
    Organizes retrieved ESG evidence
    into a structured research summary.

    It uses actual evidence and does not
    invent company information.
    """

    if not question or not question.strip():
        raise ValueError("Please provide an ESG question.")

    if not isinstance(evidence, list):
        raise ValueError("Evidence must be a list.")

    research_results = []

    for item in evidence:

        text = item.get("text", "").strip()

        if not text:
            continue

        research_results.append({
            "page_number": item.get("page_number"),
            "source": "Uploaded ESG Report",
            "information": text,
            "relevance_distance": item.get("distance")
        })

    return {
        "status": "success",
        "question": question,
        "total_sources": len(research_results),
        "research_findings": research_results,
        "message": (
            "Research findings prepared from "
            "the available ESG evidence."
        )
    }
