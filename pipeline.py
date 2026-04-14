import json
import re
from pathlib import Path
from typing import List, Dict, Optional

from embeddings.embeddings import EmbeddingsFactory
from evaluation.evaluator import RAGEvaluator
from generator.llm_chain import RAGGenerator
from ingestion.parser import parse_document
from chunking.chunker import chunk_text
from reranker.simple_reranker import SimpleReranker
from retriever.faiss_store import FAISSStore

# Load environment variables
from dotenv import load_dotenv
load_dotenv()


# Load environment variables
from dotenv import load_dotenv
import os
load_dotenv()


class DocuRAGPipeline:
    def __init__(self, embedding_model: str = None, llm_model: str = None):
        # Use environment variables with defaults
        embedding_model = embedding_model or os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        llm_model = llm_model or os.getenv("LLM_MODEL", "gpt-3.5-turbo")
        
        # Initialize each component of the RAG pipeline.
        self.embeddings = EmbeddingsFactory(model_name=embedding_model)
        self.generator = RAGGenerator(model_name=llm_model)
        self.reranker = SimpleReranker()
        self.evaluator = RAGEvaluator(embeddings_client=self.embeddings)
        self.store: Optional[FAISSStore] = None

    def ingest_documents(self, paths: List[str]) -> List[Dict]:
        # Parse each document and split the text into chunks.
        max_chunk_size = int(os.getenv("MAX_CHUNK_SIZE", "800"))
        chunk_overlap = int(os.getenv("CHUNK_OVERLAP", "150"))
        
        sources = []
        for path in paths:
            parsed = parse_document(path)
            for item in parsed:
                chunks = chunk_text(item["text"], chunk_size=max_chunk_size, overlap=chunk_overlap)
                for idx, chunk in enumerate(chunks, start=1):
                    sources.append({
                        "source": item["source"],
                        "text": chunk,
                        "chunk_id": f"{item['source']}_{idx}",
                    })
        return sources

    def build_index(self, documents: List[Dict]):
        # Convert all chunks to embeddings and store them in FAISS.
        texts = [doc["text"] for doc in documents]
        embeddings = self.embeddings.embed_documents(texts)
        for doc, embedding in zip(documents, embeddings):
            doc["embedding"] = embedding
        self.store = FAISSStore(embedding_dim=len(embeddings[0]))
        self.store.build_store(embeddings, documents)
        return self.store

    def create_multi_queries(self, question: str, max_variants: int = 3) -> List[str]:
        # Generate query variants from the question for multi-query retrieval.
        variants = [question.strip()]

        # Split by punctuation and common conjunctions to capture subtopics.
        if "," in question or ";" in question:
            variants += [piece.strip() for piece in re.split(r"[;,]", question) if piece.strip()]
        if " y " in question.lower() or " and " in question.lower():
            variants += [piece.strip() for piece in re.split(r"\b(?:y|and)\b", question, flags=re.IGNORECASE) if piece.strip()]

        # Add a shorter keyword-focused variant if the question is long.
        words = [w for w in re.findall(r"\w+", question) if len(w) > 2]
        if len(words) > 6:
            variants.append(" ".join(words[:6]))

        unique_variants = []
        seen = set()
        for variant in variants:
            normalized = variant.strip().lower()
            if normalized and normalized not in seen:
                seen.add(normalized)
                unique_variants.append(variant)
            if len(unique_variants) >= max_variants:
                break
        return unique_variants

    def query(self, question: str, top_k: int = 5, multi_query: bool = False) -> Dict[str, object]:
        # Run a RAG query: embed, retrieve, rerank, and generate the answer.
        if self.store is None:
            raise ValueError("Vector store has not been built.")

        if multi_query:
            search_queries = self.create_multi_queries(question)
            query_embeddings = [self.embeddings.embed_query(q) for q in search_queries]
            retrieved = self.store.multi_query_search(query_embeddings, k=top_k)
        else:
            query_embedding = self.embeddings.embed_query(question)
            retrieved = self.store.similarity_search(query_embedding, k=top_k)

        for doc in retrieved:
            doc["embedding"] = self.embeddings.embed_documents([doc["text"]])[0]

        primary_query_embedding = self.embeddings.embed_query(question)
        reranked = self.reranker.rerank(retrieved, primary_query_embedding)
        answer = self.generator.generate_answer(question, reranked)

        result = {
            "question": question,
            "answer": answer["answer"],
            "sources": answer["sources"],
            "retrieved": reranked,
            "query_embedding": primary_query_embedding,
        }

        if multi_query:
            result["search_queries"] = search_queries
        return result

    def evaluate_question(self, question: str) -> Dict[str, object]:
        # Load the evaluation dataset and compare a query against the expected answer.
        dataset_path = Path(__file__).parent / "evaluation" / "dataset.json"
        with open(dataset_path, "r", encoding="utf-8") as f:
            dataset = json.load(f)

        match = next((item for item in dataset if item["question"].strip().lower() == question.strip().lower()), None)
        if not match:
            return {"error": "Pregunta no encontrada en el dataset de evaluación."}

        response = self.query(question)
        answer_embedding = self.embeddings.embed_query(response["answer"])
        expected_embedding = self.embeddings.embed_query(match["expected_answer"])

        eval_metrics = self.evaluator.evaluate_question(
            answer=response["answer"],
            expected_answer=match["expected_answer"],
            retrieved=response["retrieved"],
            relevant_ids=match["relevant_docs"],
            k=5,
            answer_embedding=answer_embedding,
            expected_embedding=expected_embedding,
        )
        return {
            "response": response,
            "metrics": eval_metrics,
        }
