import chromadb
import re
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


def search(collection, question, n=3, fetch=12):
    """Find the n best distinct chunks. Identical text is merged and its pages combined."""
    query_vector = model.encode([question]).tolist()
    results = collection.query(
        query_embeddings=query_vector,
        n_results=min(fetch, collection.count()),
    )

    merged = {}  # key -> hit, kept in best-match-first order
    for text, meta in zip(results["documents"][0], results["metadatas"][0]):
        # Compares using letters only, so changing diagram numbers don't make a new result
        key = re.sub(r"[^a-zA-Z]+", " ", text).strip().lower()
        if key in merged:
            merged[key]["pages"].append(meta["page"])
        else:
            merged[key] = {"text": text, "pages": [meta["page"]], "source": meta["source"]}

    return list(merged.values())[:n]