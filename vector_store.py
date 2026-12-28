
from pathlib import Path
import hashlib

import chromadb
from sentence_transformers import SentenceTransformer

from section_chunker import build_section_chunks


# 1. Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")


# 2. Create a persistent ChromaDB database
client = chromadb.PersistentClient(path="chroma_db")


# 3. Create or open a collection
collection = client.get_or_create_collection(
    name="document_chunks",
    metadata={"hnsw:space": "cosine"}
)


# 4. Add a PDF to the database
def add_pdf(pdf_path):
    path = Path(pdf_path)
    source = path.name

    chunks = build_section_chunks(str(path))

    if not chunks:
        print(f"No text found in {source}.")
        return

    # Create stable IDs so the same PDF is not indexed twice
    file_key = hashlib.sha256(
        str(path.resolve()).encode()
    ).hexdigest()[:12]

    ids = [
        f"{file_key}_{i}"
        for i in range(len(chunks))
    ]

    existing = set(collection.get(ids=ids)["ids"])

    new_chunks = [
        (chunk, chunk_id)
        for chunk, chunk_id in zip(chunks, ids)
        if chunk_id not in existing
    ]

    if not new_chunks:
        print(f"{source} is already indexed, skipping.")
        return

    texts = [item[0]["text"] for item in new_chunks]

    embeddings = model.encode(texts).tolist()

    metadatas = [
        {
            "source": source,
            "page": item[0]["page"]
        }
        for item in new_chunks
    ]

    new_ids = [item[1] for item in new_chunks]

    collection.add(
        ids=new_ids,
        documents=texts,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"Indexed {len(new_chunks)} chunks from {source}.")


# 5. Search the database
def search(question, k=5):
    total = collection.count()

    if total == 0:
        return []

    query_embedding = model.encode(question).tolist()

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(k, total),
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    for text, metadata, distance in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        matches.append({
            "text": text,
            "source": metadata["source"],
            "page": metadata["page"],
            "score": 1 - distance
        })

    return matches


# 6. Display database information
if __name__ == "__main__":
    print("ChromaDB vector store ready.")
    add_pdf("data/automotive_electronics_can_bus_guide.pdf")
    print("Chunks in database:", collection.count())

    print("\nTesting DBC search:")
    for result in search("What is a DBC file?", k=2):
        print(f"[{result['score']:.2f}] {result['text'][:150]}")

    print("\nTesting unrelated question:")
    for result in search("What is the capital of France?", k=2):
        print(f"[{result['score']:.2f}] {result['text'][:150]}")
