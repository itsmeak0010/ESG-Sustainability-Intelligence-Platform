
from ddgs import DDGS


def search_esg_information(question, max_results=5):

    if not question or not question.strip():
        raise ValueError("Please provide a search question.")

    if not isinstance(max_results, int) or not 1 <= max_results <= 10:
        raise ValueError("max_results must be between 1 and 10.")

    try:
        # Use the same approach as the successful direct test
        search_results = list(
            DDGS().text(
                question.strip(),
                max_results=max_results
            )
        )

        results = []

        for item in search_results:
            results.append({
                "title": item.get("title", ""),
                "url": item.get("href", ""),
                "snippet": item.get("body", ""),
                "source": "External Web Search"
            })

        return {
            "status": "success" if results else "error",
            "question": question,
            "total_results": len(results),
            "results": results,
            "message": "Search completed successfully."
            if results else "No search results found."
        }

    except Exception as error:
        return {
            "status": "error",
            "question": question,
            "total_results": 0,
            "results": [],
            "message": str(error)
        }
