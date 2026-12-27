
from sentence_transformers import SentenceTransformer, util
from section_chunker import build_section_chunks
from llm import ask_gemini

# Instructions for Gemini
SYSTEM_PROMPT = (
    "You are a document assistant. Answer questions using ONLY "
    "the context provided below. "
    "If the answer is not available in the context, say: "
    "'I couldn't find that in the document.' "
    "Do not use your outside knowledge or guess. "
    "Keep answers short and clear."
)

K = 3
THRESHOLD = 0.15

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

# Load sections from the PDF
chunks = build_section_chunks(
    "data/automotive_electronics_can_bus_guide.pdf"
)

# Convert document chunks into embeddings
chunk_embeddings = model.encode(
    [chunk["text"] for chunk in chunks]
)

print(f"Ready. Loaded {len(chunks)} chunks.")


def retrieve(question):
    """Find the most relevant PDF chunks."""

    question_embedding = model.encode(question)

    scores = util.cos_sim(
        question_embedding,
        chunk_embeddings
    )[0]

    top = scores.topk(min(K, len(chunks)))

    results = []

    for score, idx in zip(top.values, top.indices):
        if score.item() >= THRESHOLD:
            results.append(chunks[int(idx)])

    return results


def answer(question):
    """Retrieve context and ask Gemini to answer."""

    found = retrieve(question)

    if not found:
        return "I couldn't find that in the document.", []

    # Prepare the retrieved context
    context = "\n\n".join(
        f"[Page {chunk['page']}]\n{chunk['text']}"
        for chunk in found
    )

    # Build the prompt
    prompt = (
        f"Context:\n{context}\n\n"
        f"Question: {question}"
    )

    # Ask Gemini
    reply = ask_gemini(prompt, SYSTEM_PROMPT)

    if reply is None:
        return "Gemini is currently unavailable. Please try later.", []

    pages = sorted({
        chunk["page"] for chunk in found
    })

    return reply, pages


# Interactive question-answering loop
while True:
    question = input("\nQuestion (or 'quit'): ")

    if question.lower() == "quit":
        break

    reply, pages = answer(question)

    print("\nGemini:", reply)

    if pages:
        print("Sources: page(s)", ", ".join(map(str, pages)))
