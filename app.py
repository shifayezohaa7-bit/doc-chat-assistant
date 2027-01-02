
import os

import streamlit as st

from rag import answer
from vector_store import add_pdf, collection

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

st.set_page_config(page_title="Doc Chat Assistant", page_icon="📄")
st.title("📄 Doc Chat Assistant")
st.caption("Ask questions about your PDFs. Answers come only from your documents.")

# Streamlit re-runs this whole file on every interaction.
if "messages" not in st.session_state:
    st.session_state.messages = []

if "processed" not in st.session_state:
    st.session_state.processed = set()


def indexed_files():
    """Names of every PDF stored in the vector database."""
    metas = collection.get(include=["metadatas"])["metadatas"]
    return sorted({m["source"] for m in metas})


def sources_text(sources):
    return "Sources: " + ", ".join(
        f"{name} (p.{page})" for name, page in sources
    )


# ---------- Sidebar: upload and list documents ----------
with st.sidebar:
    st.header("Your documents")

    uploads = st.file_uploader(
        "Upload PDFs",
        type="pdf",
        accept_multiple_files=True
    )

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

    # ---------- NEW: PDF search filter ----------
    choice = st.selectbox(
        "Search in",
        ["All documents"] + files
    )

    source = None if choice == "All documents" else choice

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

    # Build question-answer history from earlier messages.
    msgs = st.session_state.messages

    history = [
        (msgs[i]["content"], msgs[i + 1]["content"][:300])
        for i in range(0, len(msgs) - 1, 2)
    ]

    msgs.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching your documents..."):

            # Search only the selected PDF or all documents.
            reply, sources = answer(question, history, source)

        st.markdown(reply)

        if sources:
            st.caption(sources_text(sources))

    msgs.append({
        "role": "assistant",
        "content": reply,
        "sources": sources
    })
