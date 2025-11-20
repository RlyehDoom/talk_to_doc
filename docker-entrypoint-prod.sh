#!/bin/bash
set -e

echo "🚀 Starting Talk to Doc with Ollama integration..."

# Check if we should use internal or external Ollama
USE_INTERNAL_OLLAMA=${USE_INTERNAL_OLLAMA:-false}

if [ "$USE_INTERNAL_OLLAMA" = "true" ]; then
    echo "🔧 Using INTERNAL Ollama (inside container)"
    # Start Ollama server in background (redirect verbose output to /dev/null)
    echo "📦 Starting Ollama server..."
    ollama serve > /dev/null 2>&1 &
    OLLAMA_PID=$!

    # Wait for Ollama to be ready
    echo "⏳ Waiting for Ollama to be ready..."
    max_attempts=30
    attempt=0
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://localhost:11434/api/version > /dev/null 2>&1; then
            echo "✅ Ollama is ready!"
            break
        fi
        attempt=$((attempt + 1))
        echo "   Attempt $attempt/$max_attempts..."
        sleep 2
    done

    if [ $attempt -eq $max_attempts ]; then
        echo "❌ Ollama failed to start after $max_attempts attempts"
        exit 1
    fi

    # Pull LLM model if enabled and not already present
    if [ "$ENABLE_LLM_POSTPROCESSING" = "true" ]; then
        echo "🤖 LLM post-processing is enabled"
        MODEL_NAME="${LLM_MODEL:-llama3.2:1b}"

        echo "📥 Checking if model '$MODEL_NAME' is already downloaded..."
        if ollama list | grep -q "$MODEL_NAME"; then
            echo "✅ Model '$MODEL_NAME' is already available"
        else
            echo "📥 Downloading model '$MODEL_NAME' (this may take a few minutes)..."
            ollama pull "$MODEL_NAME"
            echo "✅ Model '$MODEL_NAME' downloaded successfully"
        fi
    else
        echo "⚠️  LLM post-processing is disabled (ENABLE_LLM_POSTPROCESSING=false)"
        echo "   To enable, set ENABLE_LLM_POSTPROCESSING=true in your .env file"
    fi

    # Pull metadata extraction model if enabled and not already present
    if [ "$ENABLE_LLM_METADATA_EXTRACTION" = "true" ]; then
        echo "🔍 LLM metadata extraction is enabled"
        METADATA_MODEL="${LLM_METADATA_MODEL:-gemma2}"

        echo "📥 Checking if model '$METADATA_MODEL' is already downloaded..."
        if ollama list | grep -q "$METADATA_MODEL"; then
            echo "✅ Model '$METADATA_MODEL' is already available"
        else
            echo "📥 Downloading model '$METADATA_MODEL' (this may take a few minutes)..."
            ollama pull "$METADATA_MODEL"
            echo "✅ Model '$METADATA_MODEL' downloaded successfully"
        fi

        # Pre-load model into memory for faster first use
        echo "🚀 Pre-loading model '$METADATA_MODEL' into memory..."
        echo '{"model":"'"$METADATA_MODEL"'","prompt":"test","stream":false}' | \
            curl -s -X POST http://localhost:11434/api/generate -d @- > /dev/null 2>&1 || \
            echo "⚠️  Failed to pre-load model, it will load on first use"
        echo "✅ Model pre-loaded and ready for fast inference"
    else
        echo "⚠️  LLM metadata extraction is disabled (ENABLE_LLM_METADATA_EXTRACTION=false)"
        echo "   To enable, set ENABLE_LLM_METADATA_EXTRACTION=true in your .env file"
    fi
else
    echo "🌐 Using EXTERNAL Ollama (from host via host.docker.internal)"
    echo "⏳ Checking connection to external Ollama..."

    # Extract host from LLM_OLLAMA_URL or use default
    OLLAMA_HOST=$(echo ${LLM_METADATA_OLLAMA_URL:-http://host.docker.internal:11434} | sed 's|http://||' | sed 's|/.*||')

    max_attempts=10
    attempt=0
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://$OLLAMA_HOST/api/version > /dev/null 2>&1; then
            echo "✅ Connected to external Ollama at $OLLAMA_HOST"
            break
        fi
        attempt=$((attempt + 1))
        echo "   Attempt $attempt/$max_attempts..."
        sleep 2
    done

    if [ $attempt -eq $max_attempts ]; then
        echo "❌ Could not connect to external Ollama at $OLLAMA_HOST"
        echo "❌ Production mode requires working Ollama connection. Exiting."
        exit 1
    fi

    echo "📝 Using external Ollama - assuming models are already available on host"
    if [ "$ENABLE_LLM_POSTPROCESSING" = "true" ] || [ "$ENABLE_LLM_METADATA_EXTRACTION" = "true" ]; then
        echo "   Make sure these models are pulled on your host:"
        [ "$ENABLE_LLM_POSTPROCESSING" = "true" ] && echo "   - ${LLM_MODEL:-llama3.2:1b}"
        [ "$ENABLE_LLM_METADATA_EXTRACTION" = "true" ] && echo "   - ${LLM_METADATA_MODEL:-gemma2}"
    fi
fi

# Start the FastAPI application
echo "🌐 Starting Talk to Doc API server..."
exec python -m uvicorn web.api.main:app --host 0.0.0.0 --port 8082
