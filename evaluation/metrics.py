from typing import Dict, List, Optional

import numpy as np


def precision_at_k(retrieved: List[Dict], relevant_ids: List[str], k: int) -> float:
    # Compute precision among the top-k retrieved documents.
    if k <= 0:
        return 0.0
    top_k = retrieved[:k]
    hits = sum(1 for item in top_k if item.get("source") in relevant_ids)
    return hits / k


def recall_at_k(retrieved: List[Dict], relevant_ids: List[str], k: int) -> float:
    # Compute recall among the top-k retrieved documents.
    if not relevant_ids:
        return 0.0
    top_k = retrieved[:k]
    hits = sum(1 for item in top_k if item.get("source") in relevant_ids)
    return hits / len(relevant_ids)


def semantic_similarity(a: List[float], b: List[float]) -> float:
    # Compute cosine similarity between two embedding vectors.
    a_np = np.array(a, dtype=np.float32)
    b_np = np.array(b, dtype=np.float32)
    if np.linalg.norm(a_np) == 0 or np.linalg.norm(b_np) == 0:
        return 0.0
    return float(np.dot(a_np, b_np) / (np.linalg.norm(a_np) * np.linalg.norm(b_np)))


def groundedness_score(answer: str, context: str, llm_client: Optional[object] = None) -> Optional[float]:
    # Optional grounding check using a secondary LLM prompt.
    if llm_client is None:
        return None
    prompt = (
        "Evalúa si la respuesta está respaldada por el contexto. "
        "Devuelve un número entre 0 y 1 donde 1 significa totalmente sustentada y 0 significa no sustentada.\n\n"
        f"Contexto:\n{context}\n\nRespuesta:\n{answer}\n"
    )
    if hasattr(llm_client, "invoke"):
        response = llm_client.invoke(prompt)
        response_text = getattr(response, "content", response)
    else:
        response_text = llm_client.prompt(prompt)
    try:
        return float(str(response_text).strip())
    except ValueError:
        return None
