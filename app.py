
import os
import re

import streamlit as st

from exam import generate_questions
from rag import answer
from vector_store import add_pdf, collection

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Detect exam-question requests in normal chat
EXAM_WORDS = re.compile(
    r"\b(2|5|10|two|five|ten)[- ]?marks?\b|important questions|exam questions"
    r"|questions.*expect|expect.*questions",
    re.IGNORECASE,
)

st.set_page_config(page_title="Doc Chat Assistant", page_icon="📄")
st.title("📄 Doc Chat Assistant")
st.caption("Ask questions about your PDFs. Answers come only from your documents.")

# Store information between Streamlit reruns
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


# ---------- SIDEBAR ----------
with st.sidebar:

    st.header("Your documents")

    uploads = st.file_uploader(
        "Upload PDFs",
        type="pdf",
        accept_multiple_files=True
    )

    # Save and index uploaded PDFs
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

    # Show indexed PDFs
    st.write("**Indexed files:**")

    files = indexed_files()

    if files:
        for f in files:
            st.write("•", f)
    else:
        st.write("None yet. Upload a PDF to start.")

    # Select document for normal chat
    choice = st.selectbox(
        "Search in",
        ["All documents"] + files
    )

    source = None if choice == "All documents" else choice

    st.divider()

    # ---------- EXAM QUESTION GENERATOR ----------
    with st.expander("📝 Exam questions"):

        if files:

            exam_doc = st.selectbox(
                "Document",
                files,
                key="exam_doc"
            )

            marks = st.radio(
                "Marks per question",
                [2, 5, 10],
                horizontal=True,
                key="exam_marks"
            )

            default_count = {
                2: 10,
                5: 6,
                10: 4
            }[marks]

            q_count = st.number_input(
                "How many questions",
                min_value=1,
                max_value=20,
                value=default_count,
                key=f"exam_count_{marks}"
            )

            hints = st.checkbox(
                "Include short answer hints",
                value=True
            )

            # Generate questions
            if st.button("Generate questions"):

                with st.spinner("Writing questions..."):

                    result = generate_questions(
                        exam_doc,
                        marks,
                        int(q_count),
                        hints
                    )

                # Save result for the download button
                st.session_state.exam_result = result

                st.session_state.exam_filename = (
                    f"{os.path.splitext(exam_doc)[0]}_"
                    f"{marks}_mark_questions.txt"
                )

                # Add generated questions to chat history
                st.session_state.messages.append(
                    {
                        "role": "user",
                        "content": (
                            f"Generate {int(q_count)} important "
                            f"{marks}-mark questions from {exam_doc}"
                        )
                    }
                )

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": result,
                        "sources": []
                    }
                )

                st.rerun()

            # Download generated questions
            if "exam_result" in st.session_state:

                st.download_button(
                    label="Download questions as .txt",
                    data=st.session_state.exam_result,
                    file_name=st.session_state.exam_filename,
                    mime="text/plain"
                )

        else:
            st.write("Upload a PDF first.")

    # Clear chat
    if st.button("Clear chat"):

        st.session_state.messages = []

        st.rerun()

    st.caption(
        "Don't upload confidential documents. "
        "Chunks are sent to Gemini to write answers."
    )


# ---------- CHAT ----------
# Display previous messages
for m in st.session_state.messages:

    with st.chat_message(m["role"]):

        st.markdown(m["content"])

        if m.get("sources"):
            st.caption(sources_text(m["sources"]))


# Chat input
question = st.chat_input("Ask a question about your documents")


if question:

    # Build question-answer history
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

        # Redirect exam-related requests to the exam panel
        if EXAM_WORDS.search(question):

            reply = (
                "For exam-style questions, open **📝 Exam questions** "
                "in the sidebar, pick the document and the marks "
                "(2, 5 or 10), and click **Generate questions**."
            )

            sources = []

        else:

            with st.spinner("Searching your documents..."):

                reply, sources = answer(
                    question,
                    history,
                    source
                )

        st.markdown(reply)

        if sources:
            st.caption(sources_text(sources))

    msgs.append({
        "role": "assistant",
        "content": reply,
        "sources": sources
    })
