import streamlit as st
from answer import generate_answer
from ingest import build_chunks
from search import build_index, search

st.title("Notes Assistant")

uploaded = st.file_uploader("Upload a lecture PDF", type="pdf")

if uploaded:
    chunks = build_chunks(uploaded, uploaded.name)

    if not chunks:
        st.warning("No text found. This PDF may be scanned images, so try another one.")
    else:
        st.success(f"Read {len(chunks)} chunks from {uploaded.name}")

        # Build the index once per file (not on every rerun)
        if st.session_state.get("indexed_file") != uploaded.name:
            with st.spinner("Building the search index..."):
                st.session_state.collection = build_index(chunks)
            st.session_state.indexed_file = uploaded.name

        question = st.text_input("Ask about the notes:")

        if question:
            hits = search(st.session_state.collection, question)

            with st.spinner("Thinking..."):
                answer = generate_answer(question, hits)

            st.subheader("Answer")
            st.write(answer)

            with st.expander("Sources from your notes"):
                for hit in hits:
                    st.write(f"Pages: {hit['page']} (distance {hit['distance']:.2f})")
                    st.write(hit["text"])
                    st.divider()