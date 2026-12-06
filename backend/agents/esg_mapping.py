
import re


# ESG keywords for initial classification
ESG_KEYWORDS = {
    "Environmental": [
        "carbon emissions",
        "greenhouse gas",
        "scope 1",
        "scope 2",
        "scope 3",
        "renewable energy",
        "electricity",
        "energy consumption",
        "water consumption",
        "water conservation",
        "waste management",
        "recycling",
        "climate change",
        "biodiversity"
    ],

    "Social": [
        "employee diversity",
        "workplace safety",
        "employee welfare",
        "human rights",
        "gender diversity",
        "employee engagement",
        "training",
        "health and safety",
        "community development",
        "labour practices",
        "inclusion"
    ],

    "Governance": [
        "corporate governance",
        "board of directors",
        "board independence",
        "business ethics",
        "anti-corruption",
        "transparency",
        "risk management",
        "data privacy",
        "compliance",
        "whistleblower"
    ]
}


def classify_text(text):

    text_lower = text.lower()

    results = []

    for category, keywords in ESG_KEYWORDS.items():

        matched_keywords = []

        for keyword in keywords:

            if keyword in text_lower:
                matched_keywords.append(keyword)

        if matched_keywords:

            results.append({
                "category": category,
                "matched_keywords": matched_keywords,
                "match_count": len(matched_keywords)
            })

    if not results:
        return [{
            "category": "Unclassified",
            "matched_keywords": [],
            "match_count": 0
        }]

    return results


def map_esg_document(extracted_pages):

    mapped_results = []

    for page in extracted_pages:

        page_number = page["page_number"]
        page_text = page["text"]

        classifications = classify_text(page_text)

        for classification in classifications:

            if classification["category"] != "Unclassified":

                mapped_results.append({
                    "page_number": page_number,
                    "category": classification["category"],
                    "matched_keywords": classification["matched_keywords"],
                    "match_count": classification["match_count"],
                    "source_text": page_text[:1000]
                })

    return mapped_results
