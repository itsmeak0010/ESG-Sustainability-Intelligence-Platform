
import re


def verify_extracted_values(extracted_values, evidence):
    """
    Verify extracted ESG values against original RAG evidence.
    Preserve source page numbers and flag unsupported values.
    """

    verification_results = []

    for item in extracted_values:

        value = item.get("value", "")
        page_number = item.get("page_number")

        verified = False
        matched_evidence = None

        for source in evidence:

            source_text = source.get("text", "")
            source_page = source.get("page_number")

            # Check value and page number against source evidence
            if (
                value.lower() in source_text.lower()
                and page_number == source_page
            ):
                verified = True
                matched_evidence = source
                break

        verification_results.append({
            "value": value,
            "page_number": page_number,
            "status": "verified" if verified else "unverified",
            "source_evidence": matched_evidence
        })

    verified_count = sum(
        1 for result in verification_results
        if result["status"] == "verified"
    )

    return {
        "status": "success",
        "total_checked": len(verification_results),
        "verified_count": verified_count,
        "unverified_count": (
            len(verification_results) - verified_count
        ),
        "verification_results": verification_results
    }


def verify_calculation(
    previous_value,
    current_value,
    reported_percentage
):
    """
    Verify percentage reduction mathematically.
    """

    if previous_value <= 0:
        raise ValueError(
            "Previous value must be greater than zero."
        )

    calculated_percentage = (
        (previous_value - current_value)
        / previous_value
    ) * 100

    is_correct = (
        round(calculated_percentage, 2)
        == round(reported_percentage, 2)
    )

    return {
        "status": "verified" if is_correct else "mismatch",
        "reported_percentage": reported_percentage,
        "calculated_percentage": round(
            calculated_percentage, 2
        )
    }
