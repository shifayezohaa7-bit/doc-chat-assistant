
from sentence_transformers import SentenceTransformer, util
from section_chunker import build_section_chunks

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Load section-aware chunks from the PDF
chunks = build_section_chunks(
    "data/automotive_electronics_can_bus_guide.pdf"
)

# Extract text from chunks
texts = [chunk["text"] for chunk in chunks]

# Convert all chunks into embeddings
chunk_embeddings = model.encode(texts)

print(f"Loaded {len(chunks)} chunks.")

# Search settings
K = 3
MIN_SCORE = 0.15

# Ask questions continuously
while True:
    query = input("\nQuestion (or 'quit'): ")

    if query.lower() == "quit":
        break

    # Convert question into an embedding
    query_embedding = model.encode(query)

    # Calculate similarity scores
    scores = util.cos_sim(
        query_embedding,
        chunk_embeddings
    )[0]

    # Get the top K results
    top = scores.topk(min(K, len(chunks)))

    results_found = False

    # Display relevant results
    for score, idx in zip(top.values, top.indices):

        if score.item() < MIN_SCORE:
            continue

        results_found = True
        chunk = chunks[int(idx)]

        print(
            f"\n[{score.item():.2f}] "
            f"page {chunk['page']}"
        )

        print(chunk["text"])

    # Handle questions not covered by the PDF
    if not results_found:
        print(
            "Sorry, I couldn't find relevant information "
            "in this PDF."
        )
