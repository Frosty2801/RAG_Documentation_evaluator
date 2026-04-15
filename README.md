# RAG Documentation Evaluator

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)
![FAISS](https://img.shields.io/badge/vector_store-FAISS-009688)
![Embeddings](https://img.shields.io/badge/embeddings-SentenceTransformers-orange)
![LLM](https://img.shields.io/badge/LLM-Ollama%20%7C%20OpenAI-black)

Pipeline RAG para consultar documentación técnica y evaluar la calidad de recuperación y respuesta sobre un conjunto de documentos. El proyecto combina ingestión de archivos, chunking, embeddings, búsqueda vectorial con FAISS, reranking, generación con LLM y métricas de evaluación en una interfaz simple con Streamlit.

## Tabla de contenido

- [Características](#características)
- [Arquitectura](#arquitectura)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Requisitos](#requisitos)
- [Inicio rápido](#inicio-rápido)
- [Configuración](#configuración)
- [Uso](#uso)
- [Evaluación](#evaluación)
- [Limitaciones actuales](#limitaciones-actuales)
- [Contribuciones](#contribuciones)

## Características

- Ingesta de documentos en formato `PDF`, `Markdown` y `HTML`.
- Chunking con estrategia basada en encabezados y ventana con solapamiento.
- Embeddings semánticos con `sentence-transformers`.
- Recuperación vectorial usando `FAISS`.
- Soporte para búsqueda `multi-query`.
- Reranking por similitud coseno sobre embeddings.
- Generación de respuestas con `Ollama` o `OpenAI`.
- Evaluación de recuperación y respuesta con `precision@k`, `recall@k` y similitud semántica.
- Interfaz en `Streamlit` para cargar documentos, hacer preguntas y revisar resultados.

## Arquitectura

El flujo principal del sistema está orquestado en [`pipeline.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/pipeline.py), donde cada etapa del pipeline RAG está desacoplada en módulos pequeños y fáciles de extender.

```text
Documentos -> Parser -> Chunker -> Embeddings -> FAISS -> Retriever
                                                      |
Pregunta -> Query Embedding -> Retrieval -> Reranker -> Generator -> Respuesta
                                                              |
                                                  Evaluator -> Métricas
```

### Componentes principales

- [`ingestion/parser.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/ingestion/parser.py): extrae texto desde PDF, Markdown y HTML.
- [`chunking/chunker.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/chunking/chunker.py): divide contenido por encabezados y luego por tamaño.
- [`embeddings/embeddings.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/embeddings/embeddings.py): genera embeddings para documentos y consultas.
- [`retriever/faiss_store.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/retriever/faiss_store.py): indexa embeddings y ejecuta similarity search.
- [`reranker/simple_reranker.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/reranker/simple_reranker.py): reordena resultados según similitud coseno.
- [`generator/llm_chain.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/generator/llm_chain.py): construye el contexto y genera la respuesta final con el LLM.
- [`evaluation/evaluator.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/evaluation/evaluator.py): calcula métricas de recuperación y calidad semántica.
- [`ui/app.py`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/ui/app.py): expone el sistema mediante una interfaz web con Streamlit.

## Estructura del proyecto

```text
.
├── chunking/
├── docs/
├── embeddings/
├── evaluation/
├── generator/
├── ingestion/
├── reranker/
├── retriever/
├── skills/
│   └── github-readme/
├── ui/
├── check_env.py
├── pipeline.py
└── requirements.txt
```

## Requisitos

- Python `3.10+` recomendado.
- `pip` para instalar dependencias.
- Uno de estos proveedores de modelo:
  - `Ollama` para ejecución local.
  - `OpenAI` para ejecución en la nube.

## Inicio rápido

### 1. Clona el repositorio

```bash
git clone <repo-url>
cd RAG_Documentation_evaluator
```

### 2. Crea tu entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instala dependencias

```bash
pip install -r requirements.txt
```

### 4. Configura variables de entorno

```bash
cp .env.example .env
```

### 5. Verifica la configuración

```bash
python3 check_env.py
```

### 6. Ejecuta la aplicación

```bash
streamlit run ui/app.py
```

La app carga por defecto `docs/test_document.md` y `README.md`, por lo que puedes probar el flujo sin preparación adicional.

## Configuración

El proyecto usa un archivo `.env` como fuente principal de configuración.

### Variables disponibles

| Variable | Descripción | Valor por defecto |
| --- | --- | --- |
| `USE_OLLAMA` | Usa `true` para modelos locales con Ollama y `false` para OpenAI | `true` |
| `LLM_MODEL` | Modelo principal del generador | `llama3:latest` o `gpt-3.5-turbo` |
| `OLLAMA_BASE_URL` | URL base del servidor Ollama | `http://localhost:11434` |
| `OPENAI_API_KEY` | Clave API de OpenAI cuando `USE_OLLAMA=false` | No definida |
| `EMBEDDING_MODEL` | Modelo de embeddings | `all-MiniLM-L6-v2` |
| `MAX_CHUNK_SIZE` | Tamaño máximo del chunk | `800` |
| `CHUNK_OVERLAP` | Solapamiento entre chunks | `150` |

### Ejemplo con Ollama

```env
USE_OLLAMA=true
LLM_MODEL=llama3:latest
OLLAMA_BASE_URL=http://localhost:11434
EMBEDDING_MODEL=all-MiniLM-L6-v2
MAX_CHUNK_SIZE=800
CHUNK_OVERLAP=150
```

### Ejemplo con OpenAI

```env
USE_OLLAMA=false
OPENAI_API_KEY=tu_api_key
LLM_MODEL=gpt-3.5-turbo
EMBEDDING_MODEL=all-MiniLM-L6-v2
MAX_CHUNK_SIZE=800
CHUNK_OVERLAP=150
```

### Configurar Ollama

Si vas a trabajar con modelos locales:

```bash
ollama pull llama3:latest
ollama serve
```

## Uso

### Interfaz web

Desde la barra lateral de Streamlit puedes:

- Definir rutas de documentos, una por línea.
- Activar `multi-query retrieval`.
- Construir el índice vectorial.
- Consultar preguntas y revisar respuesta, fuentes y documentos recuperados.

### Flujo típico

1. Añade documentos en `docs/` o usa rutas accesibles desde el proyecto.
2. Carga los documentos desde la UI.
3. Haz una pregunta sobre la documentación.
4. Revisa la respuesta generada y las fuentes utilizadas.

### Uso programático

También puedes usar el pipeline directamente desde Python:

```python
from pipeline import DocuRAGPipeline

pipeline = DocuRAGPipeline()

documents = pipeline.ingest_documents([
    "docs/test_document.md",
    "README.md",
])

pipeline.build_index(documents)

result = pipeline.query(
    "¿Qué es Python?",
    top_k=5,
    multi_query=True,
)

print(result["answer"])
print(result["sources"])
```

### Qué devuelve una consulta

El método `query()` retorna un diccionario con:

- `question`: pregunta original.
- `answer`: respuesta generada.
- `sources`: lista de fuentes usadas.
- `retrieved`: documentos recuperados y rerankeados.
- `query_embedding`: embedding de la consulta.
- `search_queries`: variantes de búsqueda cuando `multi_query=True`.

## Evaluación

El proyecto incluye un dataset base en [`evaluation/dataset.json`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/evaluation/dataset.json) para comparar preguntas esperadas contra la respuesta generada.

### Métricas implementadas

- `precision_at_k`
- `recall_at_k`
- `semantic_similarity`

### Ejemplo de evaluación

```python
from pipeline import DocuRAGPipeline

pipeline = DocuRAGPipeline()
documents = pipeline.ingest_documents(["docs/test_document.md", "README.md"])
pipeline.build_index(documents)

report = pipeline.evaluate_question("¿Qué es Python?")
print(report["metrics"])
```

## Limitaciones actuales

- La evaluación usa un dataset de ejemplo pequeño; no reemplaza un benchmark robusto.
- El reranker actual es simple y está basado en similitud coseno, no en un cross-encoder.
- No hay persistencia automática del índice desde la UI.
- No hay suite formal de tests automatizados en el repositorio.
- El README asume ejecución local; despliegue y observabilidad aún no están documentados.

## Contribuciones

Las contribuciones son bienvenidas. Si quieres extender el pipeline o mejorar la evaluación:

1. Crea una rama nueva.
2. Implementa tu cambio de manera acotada.
3. Valida que el flujo principal siga funcionando.
4. Abre un Pull Request con una descripción clara del cambio.

Si vas a documentar el proyecto, revisa también el skill local [`skills/github-readme/SKILL.md`](/home/cohorte5/Escritorio/RAG_Documentation_evaluator/skills/github-readme/SKILL.md), que define la estructura y estilo deseados para READMEs más profesionales.
