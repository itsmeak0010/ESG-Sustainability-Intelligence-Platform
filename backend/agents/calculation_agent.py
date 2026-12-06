
import re


def extract_esg_numbers(text, page_number=None):
    """
    Extract numerical ESG values from report text.
    Preserve the original values, units and page numbers.
    """

    if not text or not text.strip():
        return []

    results = []

    pattern = r'(?<!\w)\d[\d,]*(?:\.\d+)?\s*(?:%|tCO2e|tCO₂e|MWh|kWh|GWh|MW|GW|litres|L|kg|tonnes|tons)?'

    matches = re.finditer(pattern, text, re.IGNORECASE)

    for match in matches:
        value = match.group().strip()

        if not value:
            continue

        results.append({
            "value": value,
            "context": text[
                max(0, match.start() - 100):
                min(len(text), match.end() + 100)
            ],
            "page_number": page_number
        })

    return results


def calculate_percentage_reduction(
    previous_value,
    current_value
):
    """
    Calculate percentage reduction between two values.
    """

    if previous_value <= 0:
        raise ValueError(
            "Previous value must be greater than zero."
        )

    reduction = previous_value - current_value

    percentage = (
        reduction / previous_value
    ) * 100

    return {
        "previous_value": previous_value,
        "current_value": current_value,
        "reduction": reduction,
        "percentage_reduction": round(percentage, 2)
    }


def calculate_total(values):
    """
    Calculate the total of numerical values.
    """

    if not values:
        raise ValueError("No values provided.")

    if not all(isinstance(v, (int, float)) for v in values):
        raise ValueError("All values must be numbers.")

    return {
        "values": values,
        "total": sum(values)
    }


def process_esg_calculations(text, page_number=None):
    """
    Main Calculation Agent function.
    Extract ESG numerical evidence without inventing values.
    """

    extracted_values = extract_esg_numbers(
        text,
        page_number
    )

    return {
        "status": "success",
        "page_number": page_number,
        "total_values_found": len(extracted_values),
        "extracted_values": extracted_values
    }


def process_rag_evidence(evidence):
    """
    Process numerical ESG information retrieved
    by the RAG Agent.

    Preserve the original text and PDF page numbers.
    """

    if not isinstance(evidence, list):
        raise ValueError("Evidence must be a list.")

    all_values = []

    for item in evidence:

        if not isinstance(item, dict):
            continue

        text = item.get("text", "")
        page_number = item.get("page_number")

        if not text:
            continue

        extracted = extract_esg_numbers(
            text,
            page_number
        )

        for value in extracted:
            value["source"] = "RAG evidence"
            all_values.append(value)

    return {
        "status": "success",
        "evidence_sections": len(evidence),
        "total_values_found": len(all_values),
        "extracted_values": all_values
    }
