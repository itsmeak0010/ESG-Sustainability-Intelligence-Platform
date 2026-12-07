
import os
import time
import hashlib
from collections import OrderedDict

import numpy as np
import pymupdf
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

# Lazy-loaded Google embedding models
_document_embedding_model = None
_query_embedding_model = None

# Keep recently processed documents in memory
# Maximum two cached documents to limit RAM usage
_embedding_cache = OrderedDict()
MAX_CACHED_DOCUMENTS = 2

# Google API request settings
BATCH_SIZE = 16
BATCH_DELAY = 1.1
MAX_RETRIES = 5


def get_document_embedding_model():
    """Create the Google model for PDF document embeddings."""
    global _document_embedding_model

    if _document_embedding_model is None:
        if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
            raise ValueError(
                "Google API key is missing. Configure GOOGLE_API_KEY."
            )

        _document_embedding_model = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            task_type="RETRIEVAL_DOCUMENT",
            output_dimensionality=768,
        )

    return _document_embedding_model


def get_query_embedding_model():
    """Create the Google model for question embeddings."""
    global _query_embedding_model

    if _query_embedding_model is None:
        if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
            raise ValueError(
                "Google API key is missing. Configure GOOGLE_API_KEY."
            )

        _query_embedding_model = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=768,
        )

    return _query_embedding_model


def get_file_hash(file_path):
    """Create a stable hash to identify the PDF contents."""
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(block)

    return sha256.hexdigest()


def extract_and_chunk_pdf(file_path, chunk_size=180, overlap=40):
    """
    Extract PDF text page by page and divide it into chunks.
    Each chunk retains its original page number.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be between zero and chunk_size - 1."
        )

    document = pymupdf.open(file_path)
    chunks = []

    try:
        for page_number, page in enumerate(document, start=1):
            text = page.get_text("text").strip()

            if not text:
                continue

            words = text.split()
            start = 0

            while start < len(words):
                end = min(start + chunk_size, len(words))
                chunk_text = " ".join(words[start:end])

                if chunk_text.strip():
                    chunks.append({
                        "text": chunk_text,
                        "page_number": page_number
                    })

                if end == len(words):
                    break

                start = end - overlap

    finally:
        document.close()

    return chunks


def embed_with_retry(embed_function, content):
    """
    Execute a Google embedding request with retry handling
    for temporary quota and rate-limit errors.
    """
    for attempt in range(MAX_RETRIES):
        try:
            return embed_function(content)

        except Exception as error:
            error_message = str(error).upper()

            is_rate_limit = (
                "429" in error_message
                or "RESOURCE_EXHAUSTED" in error_message
                or "RATE_LIMIT" in error_message
                or "QUOTA" in error_message
            )

            if not is_rate_limit or attempt == MAX_RETRIES - 1:
                raise

            wait_seconds = min(5 * (2 ** attempt), 60)

            print(
                f"Google embedding quota reached. "
                f"Retrying in {wait_seconds} seconds "
                f"(attempt {attempt + 1}/{MAX_RETRIES})."
            )

            time.sleep(wait_seconds)

    raise RuntimeError("Google embedding request failed.")


def get_document_embeddings(file_path, chunks):
    """
    Retrieve cached document embeddings or generate them
    in small batches with controlled request spacing.
    """
    file_hash = get_file_hash(file_path)

    cache_key = file_hash

    # Reuse embeddings if this PDF was already processed
    if cache_key in _embedding_cache:
        print("Using cached PDF embeddings.")

        _embedding_cache.move_to_end(cache_key)

        return _embedding_cache[cache_key]

    print("Generating new PDF embeddings.")

    model = get_document_embedding_model()

    documents = [chunk["text"] for chunk in chunks]
    document_embeddings = []

    for start in range(0, len(documents), BATCH_SIZE):
        batch = documents[start:start + BATCH_SIZE]

        batch_embeddings = embed_with_retry(
            model.embed_documents,
            batch
        )

        document_embeddings.extend(batch_embeddings)

        print(
            f"Embedded {len(document_embeddings)} "
            f"of {len(documents)} chunks."
        )

        # Space out requests to reduce rate-limit pressure
        if start + BATCH_SIZE < len(documents):
            time.sleep(BATCH_DELAY)

    if len(document_embeddings) != len(chunks):
        raise ValueError(
            "The number of generated embeddings does not "
            "match the number of PDF chunks."
        )

    document_matrix = np.asarray(
        document_embeddings,
        dtype=np.float32
    )

    # Normalize vectors for cosine similarity
    document_norms = np.linalg.norm(
        document_matrix,
        axis=1,
        keepdims=True
    )

    document_matrix = document_matrix / np.maximum(
        document_norms,
        1e-12
    )

    # Cache the normalized embeddings
    _embedding_cache[cache_key] = document_matrix

    # Remove the oldest cached document when necessary
    while len(_embedding_cache) > MAX_CACHED_DOCUMENTS:
        _embedding_cache.popitem(last=False)

    return document_matrix


def retrieve_evidence(file_path, question, top_k=5):
    """
    Retrieve relevant PDF chunks using Google AI embeddings
    and cosine similarity.

    Output remains compatible with the existing orchestrator.
    """
    if not question or not question.strip():
        raise ValueError("Please provide a question.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    if not os.path.isfile(file_path):
        raise FileNotFoundError("ESG PDF file not found.")

    # Extract PDF content and preserve page numbers
    chunks = extract_and_chunk_pdf(file_path)

    if not chunks:
        raise ValueError("No extractable text found in this PDF.")

    # Get cached or newly generated document embeddings
    document_matrix = get_document_embeddings(
        file_path,
        chunks
    )

    # Generate the question embedding
    query_model = get_query_embedding_model()

    question_embedding = embed_with_retry(
        query_model.embed_query,
        question.strip()
    )

    query_vector = np.asarray(
        question_embedding,
        dtype=np.float32
    )

    query_norm = np.linalg.norm(query_vector)

    query_vector = query_vector / max(
        float(query_norm),
        1e-12
    )

    # Calculate cosine similarity
    similarities = document_matrix @ query_vector

    distances = 1.0 - similarities

    # Select the most relevant chunks
    best_indices = np.argsort(distances)[
        :min(top_k, len(chunks))
    ]

    evidence = []

    for rank, index in enumerate(best_indices, start=1):
        index = int(index)

        evidence.append({
            "rank": rank,
            "page_number": chunks[index]["page_number"],
            "text": chunks[index]["text"],
            "distance": float(distances[index])
        })

    return {
        "question": question,
        "total_chunks": len(chunks),
        "retrieved_count": len(evidence),
        "evidence": evidence
    }
