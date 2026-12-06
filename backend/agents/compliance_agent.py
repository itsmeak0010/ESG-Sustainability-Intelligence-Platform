
REQUIRED_CATEGORIES = [
    "Environmental",
    "Social",
    "Governance"
]


def check_esg_compliance(
    mapped_results,
    verification_results
):
    """
    Basic ESG disclosure and evidence compliance checks.
    Does not claim legal or regulatory certification.
    """

    category_counts = {
        category: 0
        for category in REQUIRED_CATEGORIES
    }

    for item in mapped_results:
        category = item.get("category")

        if category in category_counts:
            category_counts[category] += 1

    missing_categories = [
        category
        for category, count in category_counts.items()
        if count == 0
    ]

    verification_items = verification_results.get(
        "verification_results", []
    )

    unverified_values = [
        item for item in verification_items
        if item.get("status") != "verified"
    ]

    missing_page_references = [
        item for item in mapped_results
        if item.get("page_number") is None
    ]

    issues = []

    for category in missing_categories:
        issues.append({
            "type": "Missing ESG category",
            "category": category,
            "severity": "warning"
        })

    for item in unverified_values:
        issues.append({
            "type": "Unverified numerical value",
            "value": item.get("value"),
            "page_number": item.get("page_number"),
            "severity": "high"
        })

    for item in missing_page_references:
        issues.append({
            "type": "Missing page reference",
            "category": item.get("category"),
            "severity": "warning"
        })

    return {
        "status": "success",
        "category_coverage": category_counts,
        "missing_categories": missing_categories,
        "total_issues": len(issues),
        "issues": issues,
        "compliance_note": (
            "This is an automated preliminary ESG "
            "disclosure check, not legal certification."
        )
    }
