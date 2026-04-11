import os
import streamlit as st
from pathlib import Path
import requests

st.set_page_config(page_title="RAG AI Agent", page_icon="🤖")

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.title("🤖 RAG AI Agent")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None


def save_uploaded_file(uploaded_file) -> str:
    upload_dir = Path("uploads")
    upload_dir.mkdir(exist_ok=True)
    file_path = upload_dir / uploaded_file.name
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return str(file_path.absolute())


def ingest_document(file_path: str, metadata: dict = None):
    response = requests.post(
        f"{API_URL}/ingest", json={"file_path": file_path, "metadata": metadata}
    )
    response.raise_for_status()
    return response.json()


def query_documents(query: str, top_k: int = 5):
    response = requests.post(
        f"{API_URL}/query",
        json={"query": query, "top_k": top_k},
    )
    response.raise_for_status()
    return response.json()


def query_documents_stream(query: str, top_k: int = 5):
    response = requests.post(
        f"{API_URL}/query/stream",
        json={"query": query, "top_k": top_k},
        stream=True,
    )
    response.raise_for_status()
    return response


with st.sidebar:
    st.header("📄 Upload Documents")

    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "docx", "doc", "pptx", "ppt"],
    )

    if uploaded_file:
        with st.spinner("Saving file..."):
            file_path = save_uploaded_file(uploaded_file)
            st.success(f"Saved: {uploaded_file.name}")

        if st.button("🚀 Ingest Document"):
            with st.spinner("Ingesting document..."):
                try:
                    result = ingest_document(file_path)
                    st.success(f"Ingested! Created {result.get('chunks', '?')} chunks")
                except Exception as e:
                    st.error(f"Error: {str(e)}")

    st.divider()

    st.header("⚙️ Settings")
    top_k = st.slider("Number of sources", 1, 10, 5)
    stream_mode = st.toggle("Streaming response", value=True)

    st.divider()

    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()

    st.divider()
    st.caption("Powered by Ollama + Qdrant")

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("sources"):
            with st.expander("📚 Sources"):
                for i, source in enumerate(message["sources"], 1):
                    st.text(f"[{i}] (score: {source['score']:.3f}) {source['text']}")

if prompt := st.chat_input("Ask a question about your documents..."):
    with st.chat_message("user"):
        st.markdown(prompt)

    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                if stream_mode:
                    response = query_documents_stream(prompt, top_k)
                    full_response = st.write_stream(
                        line.decode() for line in response.iter_content(chunk_size=1)
                    )
                else:
                    result = query_documents(prompt, top_k)
                    full_response = result["answer"]
                    st.markdown(full_response)

                    if result.get("sources"):
                        with st.expander("📚 Sources"):
                            for i, source in enumerate(result["sources"], 1):
                                st.text(
                                    f"[{i}] (score: {source['score']:.3f}) {source['text']}"
                                )

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": full_response,
                        "sources": result.get("sources") if not stream_mode else None,
                    }
                )
            except Exception as e:
                st.error(f"Error: {str(e)}")
