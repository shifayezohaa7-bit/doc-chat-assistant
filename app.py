import streamlit as st
from rag import answer

st.set_page_config(page_title="Doc Chat Assistant", page_icon="📄")
st.title("📄 Doc Chat Assistant")
st.caption("Ask questions about your PDFs. Answers come only from your documents.")

# Streamlit re-runs this whole file on every interaction,
# so the conversation is kept in session_state.
if "messages" not in st.session_state:
    st.session_state.messages = []


def sources_text(sources):
    return "Sources: " + ", ".join(f"{name} (p.{page})" for name, page in sources)


# Show the conversation so far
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
        with st.spinner("Searching your documents..."):
            reply, sources = answer(question, history)
        st.markdown(reply)
        if sources:
            st.caption(sources_text(sources))

    msgs.append({"role": "assistant", "content": reply, "sources": sources})