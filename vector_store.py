
from pathlib import Path
import hashlib

import chromadb
from sentence_transformers import SentenceTransformer

from section_chunker import build_section_chunks


# ---------- Embedding model ----------
model = SentenceTransformer("all-MiniLM-L6-v2")


# ---------- ChromaDB setup ----------
client = chromadb.PersistentClient(path="chroma_db")

collection = client.get_or_create_collection(
    name="document_chunks",
    metadata={"hnsw:space": "cosine"}
)


# ---------- Add PDF ----------
def add_pdf(pdf_path):
    """Read, chunk, embed and store a PDF in ChromaDB."""

    path = Path(pdf_path)
    source = path.name

    chunks = build_section_chunks(str(path))

    if not chunks:
        print(f"No readable text found in {source}.")
        return 0

    # Create stable IDs for this PDF.
    file_hash = hashlib.sha256(
        str(path.resolve()).encode()
    ).hexdigest()[:12]

    ids = [
        f"{file_hash}_{i}"
        for i in range(len(chunks))
    ]

    # Check which chunks are already stored.
    existing_ids = set(collection.get(ids=ids)["ids"])

    new_chunks = [
        chunk
        for chunk_id, chunk in zip(ids, chunks)
        if chunk_id not in existing_ids
    ]

    new_ids = [
        chunk_id
        for chunk_id in ids
        if chunk_id not in existing_ids
    ]

    if not new_chunks:
        print(f"{source} is already indexed, skipping.")
        return 0

    texts = [chunk["text"] for chunk in new_chunks]

    embeddings = model.encode(texts).tolist()

    metadatas = [
        {
            "source": source,
            "page": chunk["page"]
        }
        for chunk in new_chunks
    ]

    collection.add(
        ids=new_ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Indexed {len(new_chunks)} chunks from {source}.")

    return len(new_chunks)


# ---------- Search PDF ----------
def search(question, k=5, source=None):
    """Return the k best chunks. If source is given, only search that PDF."""

    total = collection.count()

    if total == 0:
        return []

    q_emb = model.encode(question).tolist()

    params = {
        "query_embeddings": [q_emb],
        "n_results": min(k, total)
    }

    if source:
        params["where"] = {"source": source}

    res = collection.query(
        **params,
        include=["documents", "metadatas", "distances"]
    )

    results = []

    for doc, meta, dist in zip(
        res["documents"][0],
        res["metadatas"][0],
        res["distances"][0]
    ):
        results.append(
            {
                "text": doc,
                "page": meta["page"],
                "source": meta["source"],
                "score": 1 - dist
            }
        )

    return results


def _id_number(chunk_id):
    """Trailing number of a chunk id like 'file.pdf-12', or 0 if there isn't one."""
    tail = chunk_id.replace("_", "-").rsplit("-", 1)[-1]
    return int(tail) if tail.isdigit() else 0


def get_source_chunks(source):
    """All stored chunks of one PDF, in document order."""
    res = collection.get(where={"source": source}, include=["documents", "metadatas"])
    rows = list(zip(res["ids"], res["documents"], res["metadatas"]))
    rows.sort(key=lambda row: (row[2]["page"], _id_number(row[0])))
    return [{"text": d, "page": m["page"]} for _, d, m in rows]

# ---------- Testing ----------
if __name__ == "__main__":

    pdf_path = "data/automotive_electronics_can_bus_guide.pdf"

    add_pdf(pdf_path)

    results = search("What is a DBC file?", k=5)

    for result in results:
        print("\nScore:", round(result["score"], 3))
        print("Source:", result["source"])
        print("Page:", result["page"])
        print("Text:", result["text"][:300])
