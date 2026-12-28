
from vector_store import add_pdf, search
from llm import ask_gemini

SYSTEM_PROMPT = (
    "You answer questions using ONLY the context provided. "
    "If the answer is not in the context, say: "
    "'I couldn't find that in the document.' Do not guess. "
    "Keep answers short and clear."
)

K = 5
THRESHOLD = 0.15

# Add the PDF (skipped if already indexed)
add_pdf("data/automotive_electronics_can_bus_guide.pdf")


def answer(question):
    found = [
        r for r in search(question, K)
        if r["score"] >= THRESHOLD
    ]

    if not found:
        return "I couldn't find that in the document.", []

    context = "\n\n".join(
        f"[{c['source']}, page {c['page']}]\n{c['text']}"
        for c in found
    )

    prompt = f"Context:\n{context}\n\nQuestion: {question}"

    reply = ask_gemini(prompt, SYSTEM_PROMPT)

    if reply is None:
        return "Gemini is currently unavailable. Please try later.", []

    if "couldn't find that" in reply.lower():
        return reply, []

    best = found[0]["score"]
    cited = [
        c for c in found
        if c["score"] >= best * 0.5
    ]

    sources = sorted({
        (c["source"], c["page"]) for c in cited
    })

    return reply, sources


if __name__ == "__main__":
    while True:
        question = input("\nQuestion (or 'quit'): ")

        if question.lower() == "quit":
            break

        reply, sources = answer(question)

        print("\n" + reply)

        for source, page in sources:
            print(f"Source: {source}, page {page}")
