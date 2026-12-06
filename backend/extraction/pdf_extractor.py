
import pymupdf


def extract_pdf(file_path):
    """
    Extract text from every page of a PDF.
    Returns page-wise text and total page count.
    """

    document = pymupdf.open(file_path)

    extracted_pages = []
    full_text = ""

    try:
        for page_number, page in enumerate(document, start=1):

            page_text = page.get_text("text")

            extracted_pages.append({
                "page_number": page_number,
                "text": page_text.strip()
            })

            full_text += (
                f"\n--- Page {page_number} ---\n"
                f"{page_text}\n"
            )

        return {
            "total_pages": len(document),
            "pages": extracted_pages,
            "full_text": full_text.strip()
        }

    finally:
        document.close()
