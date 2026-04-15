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
- `docs/` : carpeta recomendada para montar la documentación fuente.

## Cómo usar

1. **Configura las variables de entorno**:
   
   Usa el archivo de ejemplo y genera tu configuración local:
   ```bash
   cp .env.example .env
   ```

   El `.env.example` viene preparado para Ollama. Si prefieres OpenAI, edita `.env` y cambia:
   ```bash
   USE_OLLAMA=false
   OPENAI_API_KEY=tu_clave_real
   LLM_MODEL=gpt-3.5-turbo
   ```

   Verifica la configuración:
   ```bash
   python3 check_env.py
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
   La interfaz carga por defecto `docs/test_document.md` y `README.md`, que ya vienen en este repositorio.
   Puedes montar tus archivos dentro de `docs/` para mantenerlos organizados.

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
