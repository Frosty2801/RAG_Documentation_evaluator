## RAG Documentation Evaluator ##

Sistema DocuRAG con evaluación de calidad para documentación técnica.

## Estructura del proyecto

- `ingestion/` : parsing de PDF, Markdown y HTML.
- `chunking/` : división de texto en fragmentos.
- `embeddings/` : generación de vectores semánticos.
- `retriever/` : índice FAISS y búsqueda de similitud.
- `reranker/` : reordenación de resultados.
- `generator/` : generación de respuestas RAG con LLM.
- `evaluation/` : métricas y dataset de evaluación.
- `ui/` : app Streamlit para preguntas y métricas.

## Cómo usar

1. **Configura las variables de entorno**:
   
   Copia el archivo de ejemplo y configura tu clave de OpenAI:
   ```bash
   cp .env.example .env
   # Edita .env y añade tu OPENAI_API_KEY real
   ```

   Verifica la configuración:
   ```bash
   python check_env.py
   ```

2. Instala dependencias:

```bash
pip install -r requirements.txt
```

3. Ejecuta la app Streamlit:

```bash
streamlit run ui/app.py
```

4. Añade tus documentos en rutas accesibles y pregunta sobre ellos.

## Variables de entorno

El proyecto usa las siguientes variables de entorno (configuradas en `.env`):

**Configuración de LLM:**
- `USE_OLLAMA`: `true` para usar modelos locales con Ollama, `false` para OpenAI (default: `true`)
- `LLM_MODEL`: Modelo a usar (default: `llama3:latest` para Ollama, `gpt-3.5-turbo` para OpenAI)
- `OLLAMA_BASE_URL`: URL base de Ollama (default: `http://localhost:11434`)

**Solo requerido para OpenAI:**
- `OPENAI_API_KEY`: Tu clave API de OpenAI (solo si `USE_OLLAMA=false`)

**Opcionales:**
- `EMBEDDING_MODEL`: Modelo de embeddings (default: `all-MiniLM-L6-v2`)
- `MAX_CHUNK_SIZE`: Tamaño máximo de chunks (default: `800`)
- `CHUNK_OVERLAP`: Solapamiento entre chunks (default: `150`)

## Configuración de Ollama

Para usar modelos locales con Ollama:

1. **Instala Ollama** (si no está instalado):
   ```bash
   # En macOS/Linux
   curl -fsSL https://ollama.ai/install.sh | sh
   ```

2. **Descarga un modelo**:
   ```bash
   ollama pull llama3:latest  # Modelo recomendado
   # o
   ollama pull mistral        # Alternativa ligera
   ```

3. **Verifica que Ollama esté ejecutándose**:
   ```bash
   ollama serve  # Inicia el servidor si no está corriendo
   ```

4. **Configura el proyecto**:
   ```bash
   cp .env.example .env
   # El .env ya está configurado para usar Ollama por defecto
   ```

El proyecto detectará automáticamente si usar Ollama o OpenAI basado en la variable `USE_OLLAMA`.

## Qué hace cada nodo

1. `ingestion/parser.py` lee PDF, Markdown y HTML.
2. `chunking/chunker.py` parte el texto en bloques con encabezados y tamaño.
3. `embeddings/embeddings.py` convierte textos en embeddings.
4. `retriever/faiss_store.py` indexa y recupera documentos.
5. `reranker/simple_reranker.py` vuelve a ordenar los resultados.
6. `generator/llm_chain.py` genera respuestas usando contexto y cita fuentes.
7. `evaluation/` mide precision, recall y similitud de respuestas.
8. `pipeline.py` orquesta el flujo completo.
