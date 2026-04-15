#!/usr/bin/env python3
"""
Script de ejemplo para probar la configuración del proyecto DocuRAG.
Verifica que las variables de entorno estén configuradas correctamente.
"""

import os
import subprocess
from dotenv import load_dotenv

def check_environment():
    """Check if required environment variables are set."""
    load_dotenv()

    use_ollama = os.getenv("USE_OLLAMA", "true").lower() == "true"
    ollama_ready = not use_ollama

    if use_ollama:
        required_vars = []
        optional_vars = ['OLLAMA_BASE_URL', 'LLM_MODEL', 'EMBEDDING_MODEL', 'MAX_CHUNK_SIZE', 'CHUNK_OVERLAP']
    else:
        required_vars = ['OPENAI_API_KEY']
        optional_vars = ['LLM_MODEL', 'EMBEDDING_MODEL', 'MAX_CHUNK_SIZE', 'CHUNK_OVERLAP']

    print("🔍 Verificando configuración del entorno...\n")

    # Check LLM provider
    if use_ollama:
        print("🤖 Usando Ollama (modelos locales)")
        # Check if Ollama is running
        try:
            result = subprocess.run(['ollama', 'list'], capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ Ollama: ejecutándose")
                ollama_ready = True
                # Check if the configured model is available
                model_name = os.getenv("LLM_MODEL", "llama3:latest")
                if model_name in result.stdout:
                    print(f"✅ Modelo {model_name}: disponible")
                else:
                    print(f"⚠️  Modelo {model_name}: no encontrado (ejecuta: ollama pull {model_name})")
                    ollama_ready = False
            else:
                print("❌ Ollama: no está ejecutándose")
        except (subprocess.TimeoutExpired, FileNotFoundError):
            print("❌ Ollama: no instalado o no accesible")
    else:
        print("☁️  Usando OpenAI (modelos en la nube)")

    # Check required variables
    missing_required = []
    for var in required_vars:
        value = os.getenv(var)
        if value and value != f'your_{var.lower()}_here':
            print(f"✅ {var}: configurado")
        else:
            print(f"❌ {var}: NO configurado")
            missing_required.append(var)

    print()

    # Check optional variables
    for var in optional_vars:
        value = os.getenv(var)
        if value:
            print(f"ℹ️  {var}: {value}")
        else:
            print(f"ℹ️  {var}: usando valor por defecto")

    print()

    if missing_required or not ollama_ready:
        print("❌ Configuración incompleta:")
        for var in missing_required:
            print(f"   - {var}")
        if use_ollama:
            print("\nAsegúrate de que Ollama esté instalado, ejecutándose y con el modelo configurado disponible.")
            print("Inicia el servicio con: ollama serve")
            print("Instala modelos con: ollama pull <model_name>")
        else:
            print("\nEdita el archivo .env y configura las variables faltantes.")
        return False
    else:
        print("✅ Configuración completa. El proyecto está listo para usar.")
        return True

if __name__ == "__main__":
    check_environment()
