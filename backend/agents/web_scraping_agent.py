
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


def scrape_esg_website(url):
    """
    Web Scraping Agent:
    Extract ESG-related text from external websites.
    """

    if not url or not url.strip():
        raise ValueError("Please provide a valid URL.")

    if urlparse(url).scheme not in ("http", "https"):
        raise ValueError("Only HTTP and HTTPS URLs are allowed.")

    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (compatible; ESGResearchBot/1.0)"
        }

        response = requests.get(
            url,
            headers=headers,
            timeout=20
        )

        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Remove unnecessary elements
        for element in soup([
            "script", "style", "nav",
            "footer", "header", "noscript"
        ]):
            element.decompose()

        title = (
            soup.title.get_text(strip=True)
            if soup.title else "No title found"
        )

        # Extract paragraph content
        paragraphs = []

        for paragraph in soup.find_all("p"):
            text = paragraph.get_text(" ", strip=True)

            if len(text) > 40:
                paragraphs.append(text)

        full_text = "\n".join(paragraphs)

        return {
            "status": "success",
            "url": url,
            "title": title,
            "total_paragraphs": len(paragraphs),
            "extracted_text": full_text[:20000]
        }

    except requests.RequestException as error:
        return {
            "status": "error",
            "url": url,
            "message": str(error)
        }

    except Exception as error:
        return {
            "status": "error",
            "url": url,
            "message": str(error)
        }


def filter_esg_content(extracted_text):

    esg_keywords = [
        "carbon emissions",
        "renewable energy",
        "climate change",
        "water conservation",
        "waste management",
        "employee welfare",
        "human rights",
        "diversity",
        "corporate governance",
        "business ethics",
        "sustainability",
        "greenhouse gas"
    ]

    if not extracted_text:
        return []

    paragraphs = extracted_text.split("\n")

    relevant_paragraphs = []

    for paragraph in paragraphs:

        paragraph_lower = paragraph.lower()

        matched_keywords = [
            keyword
            for keyword in esg_keywords
            if keyword in paragraph_lower
        ]

        if matched_keywords:
            relevant_paragraphs.append({
                "text": paragraph,
                "matched_keywords": matched_keywords
            })

    return relevant_paragraphs
