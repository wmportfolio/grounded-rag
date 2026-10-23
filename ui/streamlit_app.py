"""Simple chat UI that talks to the FastAPI backend.

Run:  streamlit run ui/streamlit_app.py
"""
import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")
API_KEY = os.getenv("APP_API_KEY", "")

st.set_page_config(page_title="Support Docs Assistant", page_icon="📄")
st.title("📄 Support Docs Assistant")
st.caption("Answers come only from company documents, with the document and page for every answer.")

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    try:
        h = httpx.get(f"{API_URL}/health", timeout=5).json()
        st.success(f"Connected · {h['chunks_indexed']} chunks indexed · {h['mode']} mode")
    except Exception:
        st.error(f"Backend not reachable at {API_URL}")
    if st.button("Clear conversation"):
        st.session_state.messages = []
        st.rerun()


def render_sources(citations):
    if not citations:
        return
    with st.expander(f"Sources ({len(citations)})"):
        for c in citations:
            st.markdown(f"**{c['title']}** — page {c['page']}  \n`{c['source']}` · relevance {c['score']:.2f}")
            st.caption(c["snippet"][:400] + ("…" if len(c["snippet"]) > 400 else ""))


for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        render_sources(m.get("citations"))

if q := st.chat_input("Ask about products, policies or procedures…"):
    history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages]
    st.session_state.messages.append({"role": "user", "content": q})
    with st.chat_message("user"):
        st.markdown(q)
    with st.chat_message("assistant"):
        with st.spinner("Searching the documents…"):
            try:
                headers = {"X-API-Key": API_KEY} if API_KEY else {}
                r = httpx.post(f"{API_URL}/chat", json={"question": q, "history": history}, headers=headers, timeout=60)
                r.raise_for_status()
                data = r.json()
                content, cites = data["answer"], data["citations"]
            except Exception as e:
                content, cites = f"⚠️ Request failed: {e}", []
        st.markdown(content)
        render_sources(cites)
    st.session_state.messages.append({"role": "assistant", "content": content, "citations": cites})
