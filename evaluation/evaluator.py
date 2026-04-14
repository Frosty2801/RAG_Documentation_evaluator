from typing import Dict, List, Optional

from .metrics import precision_at_k, recall_at_k, semantic_similarity


class RAGEvaluator:
    def __init__(self, embeddings_client: Optional[object] = None):
        # Optional embeddings client can be used for additional evaluation logic.
        self.embeddings_client = embeddings_client

    def evaluate_retrieval(self, retrieved: List[Dict], relevant_ids: List[str], k: int = 5) -> Dict[str, float]:
        # Compute retrieval metrics for the top-k list.
        return {
            "precision_at_k": precision_at_k(retrieved, relevant_ids, k),
            "recall_at_k": recall_at_k(retrieved, relevant_ids, k),
        }

    def evaluate_answer(self, answer: str, expected_answer: str, answer_embedding: Optional[List[float]] = None, expected_embedding: Optional[List[float]] = None) -> Dict[str, Optional[float]]:
        # Compare the generated answer to the expected answer.
        similarity = None
        if answer_embedding is not None and expected_embedding is not None:
            similarity = semantic_similarity(answer_embedding, expected_embedding)
        return {
            "semantic_similarity": similarity,
            "expected_answer": expected_answer,
        }

    def evaluate_question(self, answer: str, expected_answer: str, retrieved: List[Dict], relevant_ids: List[str], k: int = 5, answer_embedding: Optional[List[float]] = None, expected_embedding: Optional[List[float]] = None) -> Dict[str, Optional[float]]:
        # Combine retrieval and answer quality metrics into a single report.
        retrieval_metrics = self.evaluate_retrieval(retrieved, relevant_ids, k)
        answer_metrics = self.evaluate_answer(answer, expected_answer, answer_embedding, expected_embedding)
        return {
            **retrieval_metrics,
            **answer_metrics,
        }
    
