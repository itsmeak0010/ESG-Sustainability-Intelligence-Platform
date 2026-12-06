
import pymupdf
import chromadb
import uuid

from sentence_transformers import SentenceTransformer


# Load the embedding model only when needed
_embedding_model = None


def get_embedding_model():
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

    return _embedding_model


def extract_and_chunk_pdf(file_path, chunk_size=180, overlap=40):
    """
    Extract text page by page and divide it into chunks.
    Each chunk retains its original PDF page number.
    """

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
    Search PDF chunks using semantic similarity.
    Return the most relevant evidence and page numbers.
    """

    if not question or not question.strip():
        raise ValueError("Please provide a question.")

    # Extract PDF content
    chunks = extract_and_chunk_pdf(file_path)

    if not chunks:
        raise ValueError(
            "No extractable text found in this PDF."
        )

    # Load embedding model
    model = get_embedding_model()

    documents = [chunk["text"] for chunk in chunks]

    # Generate embeddings
    embeddings = model.encode(
        documents,
        convert_to_numpy=True
    ).tolist()

    # Create temporary ChromaDB collection
    client = chromadb.Client()

    collection = client.create_collection(
        name=f"esg_{uuid.uuid4().hex[:20]}",
        metadata={"hnsw:space": "cosine"}
    )

    try:
        # Store document chunks and embeddings
        collection.add(
            ids=[
                str(i) for i in range(len(chunks))
            ],
            documents=documents,
            embeddings=embeddings,
            metadatas=[
                {"page_number": chunk["page_number"]}
                for chunk in chunks
            ]
        )

        # Convert user question into an embedding
        question_embedding = model.encode(
            [question],
            convert_to_numpy=True
        ).tolist()

        # Search for relevant chunks
        results = collection.query(
            query_embeddings=question_embedding,
            n_results=min(top_k, len(chunks))
        )

        evidence = []

        for i, text in enumerate(results["documents"][0]):

            evidence.append({
                "rank": i + 1,
                "page_number": results["metadatas"][0][i][
                    "page_number"
                ],
                "text": text,
                "distance": results["distances"][0][i]
            })

        return {
            "question": question,
            "total_chunks": len(chunks),
            "retrieved_count": len(evidence),
            "evidence": evidence
        }

    finally:
        client.delete_collection(collection.name)
