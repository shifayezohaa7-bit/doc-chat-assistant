import glob
import re

from vector_store import add_pdf, search
from llm import ask_gemini

SYSTEM_PROMPT = (
    "You answer questions using ONLY the context provided. "
    "If the question has several parts, answer each part you can find in the context, "
    "and clearly say which part you couldn't find. "
    "If the context mentions a term but never defines it, say so instead of "
    "giving a different term as the answer. "
    "If none of it is in the context, say exactly: 'I couldn't find that in the document.' "
    "Do not guess. Keep answers short and clear."
)
NOT_FOUND = "I couldn't find that in the document."
K = 5  # chunks to fetch per search
THRESHOLD = 0.15  # ignore chunks scoring below this
STRONG_RATIO = 0.7  # a chunk is a citation candidate if it scores >= 70% of the best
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


def retrieve_all(question, source=None):
    """Search for each sub-question, merge results, and mark the strong matches."""
    merged = {}
    for q in split_question(question):
        results = [r for r in search(q, K, source) if r["score"] >= THRESHOLD]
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


def overlap(reply, chunk_text):
    """Fraction of the answer's longer words that also appear in the chunk."""
    words = set(re.findall(r"[a-z0-9]{4,}", reply.lower()))
    if not words:
        return 0
    chunk_words = set(re.findall(r"[a-z0-9]{4,}", chunk_text.lower()))
    return len(words & chunk_words) / len(words)


def clean_question(question):
    """Ask Gemini to fix typos and text-speak. Returns the original if that fails."""
    prompt = (
        "Fix the spelling and expand any text-speak in this question so it is clear, "
        "without changing its meaning or adding information. "
        "Return only the corrected question.\n\n" + question
    )
    fixed = ask_gemini(prompt)
    return fixed.strip() if fixed else question


def answer_once(standalone, source=None):
    """Retrieve, ask Gemini, and pick sources. Returns (reply, sources, refused)."""
    found = retrieve_all(standalone, source)
    if not found:
        return NOT_FOUND, [], True

    context = "\n\n".join(
        f"[{c['source']}, page {c['page']}]\n{c['text']}" for c in found
    )
    prompt = f"Context:\n{context}\n\nQuestion: {standalone}"

    reply = ask_gemini(prompt, SYSTEM_PROMPT)
    if reply is None:
        return "Gemini is currently unavailable. Please try later.", [], False

    # a plain refusal gets no sources
    if reply.strip().lower().startswith("i couldn't find that in the document") and len(reply) < 80:
        return reply, [], True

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

    # keep only chunks whose text really supports the answer
    supported = [c for c in cited if overlap(reply, c["text"]) >= 0.3]
    cited = supported or cited  # never end up with no sources for a real answer

    sources = sorted({(c["source"], c["page"]) for c in cited[:MAX_SOURCES]})
    return reply, sources, False


def answer(question, history=None, source=None):
    """Return (reply_text, list_of_(source, page)) for a question.

    If source is given, only that PDF is searched.
    """
    standalone = rewrite_question(question, history or [])
    reply, sources, refused = answer_once(standalone, source)

    if refused:  # one retry with a cleaned-up version of the question
        fixed = clean_question(standalone)
        if fixed.lower() != standalone.lower():
            print(f"(retrying with: {fixed})")
            reply, sources, refused = answer_once(fixed, source)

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
        for src, page in sources:
            print(f"Source: {src}, page {page}")

        history.append((question, reply[:300]))  # keep answers short to save tokens