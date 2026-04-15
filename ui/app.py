import sys
from pathlib import Path

import streamlit as st

# Ensure the repository root is on sys.path for package imports.
ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from pipeline import DocuRAGPipeline


st.set_page_config(page_title="DocuRAG Evaluator", layout="wide")

st.title("DocuRAG con Evaluación")
st.write("Haz preguntas sobre la documentación y mira las métricas de calidad.")

# Keep the pipeline alive across Streamlit reruns.
if "pipeline" not in st.session_state:
    st.session_state.pipeline = DocuRAGPipeline()

pipeline = st.session_state.pipeline

with st.sidebar:
    st.header("Configuración")
    document_paths = st.text_area(
        "Rutas de documentos (una por línea)",
        value="docs/test_document.md\nREADME.md",
        height=120,
    ).splitlines()
    use_multi_query = st.checkbox("Use multi-query retrieval", value=False)
    if st.button("Cargar documentos"):
        try:
            documents = pipeline.ingest_documents([path.strip() for path in document_paths if path.strip()])
            pipeline.build_index(documents)
            st.session_state.pipeline = pipeline
            st.success(f"Indexados {len(documents)} fragmentos de texto.")
        except Exception as exc:
            st.error(f"Error: {exc}")

question = st.text_input("Pregunta")
if st.button("Consultar") and question:
    if pipeline.store is None:
        st.error("Primero debes cargar los documentos.")
    else:
        result = pipeline.query(question, top_k=5, multi_query=use_multi_query)
        st.subheader("Respuesta")
        st.write(result["answer"])
        st.subheader("Fuentes usadas")
        st.write(result["sources"])
        if use_multi_query:
            st.subheader("Search queries")
            st.write(result.get("search_queries", []))
        st.subheader("Documentos recuperados")
        for doc in result["retrieved"]:
            st.write(f"- {doc.get('source')} (score: {doc.get('rerank_score', doc.get('score')):.3f})")
