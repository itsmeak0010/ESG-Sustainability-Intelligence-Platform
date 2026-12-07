import os

import numpy as np
import pymupdf
from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

load_dotenv()

# Load Google embedding models only when needed
_document_embedding_model = None
_query_embedding_model = None


def get_document_embedding_model():
    """Create the Google model for PDF document embeddings."""
    global _document_embedding_model

    if _document_embedding_model is None:
        if not os.getenv("GOOGLE_API_KEY") and not os.getenv("GEMINI_API_KEY"):
            raise ValueError("Google API key is missing. Configure GOOGLE_API_KEY.")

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
            raise ValueError("Google API key is missing. Configure GOOGLE_API_KEY.")

        _query_embedding_model = GoogleGenerativeAIEmbeddings(
            model="gemini-embedding-001",
            task_type="RETRIEVAL_QUERY",
            output_dimensionality=768,
        )

    return _query_embedding_model


def extract_and_chunk_pdf(file_path, chunk_size=180, overlap=40):
    """
    Extract PDF text page by page and divide it into chunks.
    Each chunk retains its original page number.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be between zero and chunk_size - 1.")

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


def retrieve_evidence(file_path, question, top_k=5):
    """
    Retrieve relevant PDF chunks using Google AI embeddings
    and cosine similarity.

    The output structure remains compatible with the existing
    ESG orchestrator.
    """
    if not question or not question.strip():
        raise ValueError("Please provide an ESG question.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    # Extract PDF content
    chunks = extract_and_chunk_pdf(file_path)

    if not chunks:
        raise ValueError("No extractable text found in this PDF.")

    documents = [chunk["text"] for chunk in chunks]

    # Get document and question embedding models
    document_model = get_document_embedding_model()
    query_model = get_query_embedding_model()

    # Generate document embeddings in batches
    document_embeddings = []

    for start in range(0, len(documents), 100):
        batch = documents[start:start + 100]
        batch_embeddings = document_model.embed_documents(batch)
        document_embeddings.extend(batch_embeddings)

    # Generate question embedding
    question_embedding = query_model.embed_query(question.strip())

    # Convert embeddings to NumPy arrays
    document_matrix = np.asarray(
        document_embeddings,
        dtype=np.float32
    )

    query_vector = np.asarray(
        question_embedding,
        dtype=np.float32
    )

    # Calculate cosine similarity
    document_norms = np.linalg.norm(
        document_matrix,
        axis=1,
        keepdims=True
    )

    query_norm = np.linalg.norm(query_vector)

    document_matrix = document_matrix / np.maximum(
        document_norms, 1e-12
    )

    query_vector = query_vector / max(float(query_norm), 1e-12)

    similarities = document_matrix @ query_vector

    # Convert similarity into cosine distance
    distances = 1.0 - similarities

    # Select the most relevant chunks
    best_indices = np.argsort(distances)[:min(top_k, len(chunks))]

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
