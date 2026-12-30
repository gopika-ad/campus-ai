import streamlit as st
import rag

st.title("Campus AI: ask your syllabus")
st.caption("Runs fully on this laptop. No cloud, no API key.")
method = st.sidebar.radio("Retrieval", ["hybrid", "dense"])
try:
    chunks, vecs = rag.load()
except FileNotFoundError:
    st.error("Run `python rag.py` first to index the PDF.")
    st.stop()

q = st.text_input("Your question")
if q:
    with st.spinner("Thinking..."):
        ans, hits, secs = rag.answer(q, chunks, vecs, method)
    st.write(ans)
    st.caption(f"{secs:.1f} s")
    st.subheader("Passages used")
    for h in hits:
        with st.expander(f"Page {h['page']}"):
            st.write(h["text"])
