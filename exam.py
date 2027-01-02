from llm import ask_gemini
from vector_store import get_source_chunks

MAX_CHARS = 100_000  # soft limit (~25k tokens); longer PDFs are sampled evenly

SYSTEM_PROMPT = (
    "You are an experienced university examiner. Write exam questions ONLY from the "
    "study material provided, never from outside knowledge. Choose the most important "
    "and most examinable topics, cover different parts of the material, and do not "
    "repeat a topic."
)

STYLES = {
    2: (
        "2-mark questions: short-answer questions such as definitions, 'what is', "
        "'list', 'state' or 'differentiate in one line'. Each should be answerable "
        "in 2-3 sentences."
    ),
    5: (
        "5-mark questions: 'explain', 'describe', 'differentiate between' or "
        "'write short notes on' questions. Each should be answerable in about "
        "5-6 points or one page."
    ),
    10: (
        "10-mark questions: detailed questions on major topics, such as 'explain in "
        "detail with a neat diagram or code', often in two parts (a) and (b). Each "
        "should need a long answer with examples."
    ),
}


def build_material(source):
    """All text of one PDF in page order. Very long PDFs are sampled evenly."""
    chunks = get_source_chunks(source)
    if not chunks:
        return ""

    total = sum(len(c["text"]) for c in chunks)
    if total > MAX_CHARS:
        keep = max(1, int(len(chunks) * MAX_CHARS / total))
        chunks = [chunks[int(i * len(chunks) / keep)] for i in range(keep)]

    return "\n\n".join(f"[Page {c['page']}]\n{c['text']}" for c in chunks)


def generate_questions(source, marks, count, hints=True):
    material = build_material(source)
    if not material:
        return "I couldn't read any text from this document."

    if hints:
        hint_rule = (
            "After each question add one line starting with 'Hint:' that lists the "
            "key points a good answer should cover. "
        )
    else:
        hint_rule = "Do not include answers or hints. "

    prompt = (
        f"Study material ({source}):\n\n{material}\n\n"
        f"Task: write {count} important {STYLES[marks]}\n"
        "Number the questions. Put each sub-part such as (a) and (b) on its own "
        "line, with a blank line between parts. After each question, note the page "
        "it is based on in the form (Page X). " + hint_rule +
        "If the material does not contain enough distinct topics, write fewer "
        "questions instead of inventing topics."
    )

    reply = ask_gemini(prompt, SYSTEM_PROMPT)
    if reply is None:
        return "Gemini is currently unavailable. Please try later."

    return (
        f"**Likely {marks}-mark questions from {source}**\n\n{reply}\n\n"
        "_These are practice questions based on the document's main topics. "
        "They are not a guarantee of what will be asked._"
    )