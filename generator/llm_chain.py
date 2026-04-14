import os
from typing import Dict, List, Optional

from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage


DEFAULT_PROMPT = (
    "Eres un asistente técnico experto. Usa solo el contexto provisto y responde con precisión. "
    "Si no conoces la respuesta, di honestamente que no puedes responder. "
    "Incluye referencias claras a las fuentes usando el campo [source].\n\n"
    "Contexto:\n{context}\n\nPregunta:\n{question}\n"
)


class RAGGenerator:
    def __init__(self, model_name: str = None, temperature: float = 0.0):
        # Determine which LLM to use based on environment or model_name
        self.model_name = model_name or os.getenv("LLM_MODEL", "llama3:latest")
        self.temperature = temperature

        # Check if model_name contains 'ollama' or is a known Ollama model
        ollama_models = ['llama3', 'llama2', 'mistral', 'codellama', 'gemma', 'phi']
        use_ollama = any(ollama_model in self.model_name.lower() for ollama_model in ollama_models) or \
                    os.getenv("USE_OLLAMA", "true").lower() == "true"

        if use_ollama:
            # Use Ollama for local models
            self.client = ChatOllama(
                model=self.model_name,
                temperature=self.temperature,
                base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
            )
        else:
            # Use OpenAI for cloud models
            self.client = ChatOpenAI(
                model_name=self.model_name,
                temperature=self.temperature
            )

    def build_context(self, retrieved: List[Dict[str, str]], max_chars: int = 2500) -> str:
        # Assemble the highest-scored retrieved docs into a prompt context.
        sorted_docs = sorted(retrieved, key=lambda item: item.get("rerank_score", item.get("score", 0.0)), reverse=True)
        chunks = []
        total = 0
        for doc in sorted_docs:
            text = doc.get("text", "")
            if not text:
                continue
            if total + len(text) > max_chars:
                break
            chunks.append(f"### Fuente: {doc.get('source', 'unknown')}\n{text}")
            total += len(text)
        return "\n\n".join(chunks)

    def generate_answer(self, question: str, retrieved: List[Dict[str, str]], instructions: Optional[str] = None) -> Dict[str, str]:
        # Generate a final answer from the LLM using the retrieved context.
        context = self.build_context(retrieved)
        prompt = instructions or DEFAULT_PROMPT
        prompt = prompt.format(context=context, question=question)

        messages = [
            SystemMessage(content=prompt),
            HumanMessage(content="Por favor responde en español si la pregunta está en español."),
        ]
        response = self.client.invoke(messages)
        return {
            "answer": response.content.strip(),
            "sources": [doc.get("source") for doc in retrieved],
        }
