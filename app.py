import os
import re

import streamlit as st

from exam import generate_questions
from rag import answer
from vector_store import add_pdf, collection

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Chat messages that ask for exam questions are pointed to the sidebar panel
EXAM_WORDS = re.compile(
    r"\b(2|5|10|two|five|ten)[- ]?marks?\b|important questions|exam questions"
    r"|questions.*expect|expect.*questions",
    re.IGNORECASE,
)

st.set_page_config(page_title="Doc Chat Assistant", page_icon="📄")
st.title("📄 Doc Chat Assistant")
st.caption("Ask questions about your PDFs. Answers come only from your documents.")

# Streamlit re-runs this whole file on every interaction,
# so anything we want to keep lives in session_state.
if "messages" not in st.session_state:
    st.session_state.messages = []
if "processed" not in st.session_state:
    st.session_state.processed = set()


def indexed_files():
    """Names of every PDF stored in the vector database."""
    metas = collection.get(include=["metadatas"])["metadatas"]
    return sorted({m["source"] for m in metas})


def sources_text(sources):
    return "Sources: " + ", ".join(f"{name} (p.{page})" for name, page in sources)


# ---------- Sidebar: upload, choose documents, exam questions ----------
with st.sidebar:
    st.header("Your documents")
    uploads = st.file_uploader("Upload PDFs", type="pdf", accept_multiple_files=True)

    for up in uploads or []:
        name = os.path.basename(up.name)
        if name in st.session_state.processed:
            continue

        path = os.path.join(UPLOAD_DIR, name)
        with open(path, "wb") as f:
            f.write(up.getbuffer())

        with st.spinner(f"Reading {name}..."):
            try:
                count = add_pdf(path)
                if count:
                    st.success(f"Added {name} ({count} chunks)")
                else:
                    st.info(f"{name} was already added.")
            except Exception:
                st.error(
                    f"Couldn't read text from {name}. "
                    "It may be a scanned PDF (pictures of pages)."
                )
        st.session_state.processed.add(name)

    st.divider()
    st.write("**Indexed files:**")
    files = indexed_files()
    if files:
        for f in files:
            st.write("•", f)
    else:
        st.write("None yet. Upload a PDF to start.")

    choice = st.selectbox("Search in", ["All documents"] + files)
    source = None if choice == "All documents" else choice

    st.divider()
    with st.expander("📝 Exam questions"):
        if files:
            exam_doc = st.selectbox("Document", files, key="exam_doc")
            marks = st.radio(
                "Marks per question", [2, 5, 10], horizontal=True, key="exam_marks"
            )
            default_count = {2: 10, 5: 6, 10: 4}[marks]
            q_count = st.number_input(
                "How many questions",
                min_value=1,
                max_value=20,
                value=default_count,
                key=f"exam_count_{marks}",
            )
            hints = st.checkbox("Include short answer hints", value=True)

            if st.button("Generate questions"):
                with st.spinner("Writing questions..."):
                    result = generate_questions(exam_doc, marks, int(q_count), hints)
                st.session_state.messages.append(
                    {
                        "role": "user",
                        "content": f"Generate {int(q_count)} important "
                        f"{marks}-mark questions from {exam_doc}",
                    }
                )
                st.session_state.messages.append(
                    {"role": "assistant", "content": result, "sources": []}
                )
        else:
            st.write("Upload a PDF first.")

    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

    st.caption(
        "Don't upload confidential documents. "
        "Chunks are sent to Gemini to write answers."
    )

# ---------- Chat ----------
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("sources"):
            st.caption(sources_text(m["sources"]))

question = st.chat_input("Ask a question about your documents")

if question:
    # Build (question, short answer) history from earlier messages
    msgs = st.session_state.messages
    history = [
        (msgs[i]["content"], msgs[i + 1]["content"][:300])
        for i in range(0, len(msgs) - 1, 2)
    ]

    msgs.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        if EXAM_WORDS.search(question):
            reply = (
                "For exam-style questions, open **📝 Exam questions** in the sidebar, "
                "pick the document and the marks (2, 5 or 10), and click "
                "**Generate questions**."
            )
            sources = []
        else:
            with st.spinner("Searching your documents..."):
                reply, sources = answer(question, history, source)
        st.markdown(reply)
        if sources:
            st.caption(sources_text(sources))

    msgs.append({"role": "assistant", "content": reply, "sources": sources})