import chromadb
from sentence_transformers import SentenceTransformer

# Loads once, the first time this file is imported
model = SentenceTransformer("all-MiniLM-L6-v2")


def build_index(chunks):
    """Turn every chunk into numbers (an embedding) and store them in Chroma."""
    client = chromadb.EphemeralClient()  # lives in memory, nothing saved to disk
    try:
        client.delete_collection("notes")
    except Exception:
        pass  # nothing to delete the first time
    collection = client.create_collection("notes")

    texts = [c["text"] for c in chunks]
    vectors = model.encode(texts).tolist()

    collection.add(
        ids=[str(i) for i in range(len(chunks))],
        documents=texts,
        embeddings=vectors,
        metadatas=[{"source": c["source"], "page": c["page"]} for c in chunks],
    )
    return collection


def search(collection, question, n=3):
    """Find the n chunks whose meaning is closest to the question.
    Each hit includes a distance: smaller means a closer match."""
    query_vector = model.encode([question]).tolist()
    results = collection.query(
        query_embeddings=query_vector,
        n_results=min(n, collection.count()),
    )

    hits = []
    for text, meta, distance in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        hits.append(
            {
                "text": text,
                "page": meta["page"],
                "source": meta["source"],
                "distance": distance,
            }
        )
    return hits