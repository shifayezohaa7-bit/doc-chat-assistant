import glob
import re

from vector_store import add_pdf, search
from llm import ask_gemini

SYSTEM_PROMPT = (
    "You answer questions using ONLY the context provided. "
    "If the question has several parts, answer each part you can find in the context, "
    "and clearly say which part you couldn't find. "
    "If none of it is in the context, say exactly: 'I couldn't find that in the document.' "
    "If the context mentions a term but never defines it, say so instead of "
    "giving a different term as the answer. "
    "Do not guess. Keep answers short and clear."
)
NOT_FOUND = "I couldn't find that in the document."
K = 5  # chunks to fetch per search
THRESHOLD = 0.15  # ignore chunks scoring below this
STRONG_RATIO = 0.7  # a chunk is "cited" if it scores >= 70% of the best chunk
MAX_SOURCES = 4  # total cited pages shown
MAX_PER_FILE = 2  # at most this many cited pages from any one PDF

# Index every PDF in the data folder (already-indexed files are skipped)
for pdf_path in glob.glob("data/*.pdf"):
    add_pdf(pdf_path)


def rewrite_question(question, history):
    """Turn a follow-up like 'why is it useful?' into a standalone question."""
    if not history:
        return question

    recent = history[-3:]  # last 3 exchanges are enough
    convo = "\n".join(f"User: {q}\nAssistant: {a}" for q, a in recent)
    prompt = (
        "Given this conversation, rewrite the user's last question so it makes sense "
        "on its own, replacing words like 'it', 'that' or 'they' with what they refer to. "
        "If it is already clear on its own, return it unchanged. "
        "Return only the question.\n\n"
        f"Conversation:\n{convo}\n\nLast question: {question}"
    )
    rewritten = ask_gemini(prompt)
    if not rewritten:
        return question

    rewritten = rewritten.strip()
    if rewritten != question:
        print(f"(searching for: {rewritten})")
    return rewritten


def split_question(question):
    """Break a multi-part question into simple questions (only if it looks multi-part)."""
    if " and " not in question.lower() and question.count("?") < 2:
        return [question]

    prompt = (
        "Split this into separate simple questions, one per line. "
        "If it is already a single question, return it unchanged. "
        "Return only the questions, nothing else.\n\n" + question
    )
    reply = ask_gemini(prompt)
    if reply is None:
        return [question]

    parts = []
    for line in reply.splitlines():
        line = re.sub(r"^\s*(?:[-•*]|\d+[.)])\s*", "", line).strip()
        if line:
            parts.append(line)
    return parts or [question]


def retrieve_all(question):
    """Search for each sub-question, merge results, and mark the strong matches."""
    merged = {}
    for q in split_question(question):
        results = [r for r in search(q, K) if r["score"] >= THRESHOLD]
        if not results:
            continue
        best = results[0]["score"]  # results come back best-first
        for r in results:
            key = (r["source"], r["page"], r["text"][:50])
            strong = r["score"] >= best * STRONG_RATIO
            if key not in merged:
                merged[key] = {**r, "strong": strong}
            else:
                merged[key]["strong"] = merged[key]["strong"] or strong
                merged[key]["score"] = max(merged[key]["score"], r["score"])
    return sorted(merged.values(), key=lambda r: r["score"], reverse=True)


def answer(question, history=None):
    """Return (reply_text, list_of_(source, page)) for a question."""
    standalone = rewrite_question(question, history or [])
    found = retrieve_all(standalone)
    if not found:
        return NOT_FOUND, []

    context = "\n\n".join(
        f"[{c['source']}, page {c['page']}]\n{c['text']}" for c in found
    )
    prompt = f"Context:\n{context}\n\nQuestion: {standalone}"

    reply = ask_gemini(prompt, SYSTEM_PROMPT)
    if reply is None:
        return "Gemini is currently unavailable. Please try later.", []

    # a plain refusal gets no sources
    if reply.strip().lower().startswith("i couldn't find that in the document") and len(reply) < 80:
        return reply, []

    # cite strong chunks, but never let one PDF crowd out the others
    cited = []
    per_file = {}
    for c in found:  # found is sorted best-first
        if not c["strong"]:
            continue
        if per_file.get(c["source"], 0) >= MAX_PER_FILE:
            continue
        per_file[c["source"]] = per_file.get(c["source"], 0) + 1
        cited.append(c)

    sources = sorted({(c["source"], c["page"]) for c in cited[:MAX_SOURCES]})
    return reply, sources


if __name__ == "__main__":
    print("\nDoc Chat Assistant ready!")
    print("Ask questions about your PDFs. Type 'quit' to exit.")

    history = []  # list of (question, short_answer)

    while True:
        question = input("\nQuestion: ").strip()
        if question.lower() == "quit":
            break
        if not question:
            continue

        reply, sources = answer(question, history)
        print("\nGemini:", reply)
        for source, page in sources:
            print(f"Source: {source}, page {page}")

        history.append((question, reply[:300]))  # keep answers short to save tokens