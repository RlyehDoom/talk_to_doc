#!/bin/bash
set -e

echo "🚀 Starting Talk to Doc API..."

# Check if Ollama is needed
OLLAMA_NEEDED=false
if [ "$ENABLE_LLM_POSTPROCESSING" = "true" ] || [ "$ENABLE_LLM_METADATA_EXTRACTION" = "true" ]; then
    OLLAMA_NEEDED=true
fi

if [ "$OLLAMA_NEEDED" = "true" ]; then
    # Extract host from LLM_METADATA_OLLAMA_URL or use default
    OLLAMA_HOST=$(echo ${LLM_METADATA_OLLAMA_URL:-http://localhost:11434} | sed 's|http://||' | sed 's|/.*||')

    echo "🌐 Using EXTERNAL Ollama at: http://$OLLAMA_HOST"
    echo "⏳ Checking connection to external Ollama..."

    max_attempts=10
    attempt=0
    while [ $attempt -lt $max_attempts ]; do
        if curl -s http://$OLLAMA_HOST/api/version > /dev/null 2>&1; then
            echo "✅ Connected to external Ollama at $OLLAMA_HOST"

            # Check if required models are available
            echo "📝 Verifying required models on external Ollama..."

            # Check LLM post-processing model
            if [ "$ENABLE_LLM_POSTPROCESSING" = "true" ]; then
                MODEL_NAME="${LLM_MODEL:-llama3.2:1b}"
                if curl -s http://$OLLAMA_HOST/api/tags | grep -q "\"$MODEL_NAME\""; then
                    echo "   ✅ Model '$MODEL_NAME' is available"
                else
                    echo "   ⚠️  Model '$MODEL_NAME' not found - pull it on host: ollama pull $MODEL_NAME"
                fi
            fi

            # Check metadata extraction model
            if [ "$ENABLE_LLM_METADATA_EXTRACTION" = "true" ]; then
                METADATA_MODEL="${LLM_METADATA_MODEL:-gemma2}"
                if curl -s http://$OLLAMA_HOST/api/tags | grep -q "\"$METADATA_MODEL\""; then
                    echo "   ✅ Model '$METADATA_MODEL' is available"
                else
                    echo "   ⚠️  Model '$METADATA_MODEL' not found - pull it on host: ollama pull $METADATA_MODEL"
                fi
            fi

            break
        fi
        attempt=$((attempt + 1))
        echo "   Attempt $attempt/$max_attempts..."
        sleep 2
    done

    if [ $attempt -eq $max_attempts ]; then
        echo "❌ Could not connect to external Ollama at $OLLAMA_HOST"
        echo "❌ Production mode requires working Ollama connection when LLM features are enabled. Exiting."
        exit 1
    fi
else
    echo "ℹ️  Ollama not needed - LLM features are disabled"
fi

# Start the FastAPI application
echo "🌐 Starting Talk to Doc API server on port 8082..."
exec python -m uvicorn web.api.main:app --host 0.0.0.0 --port 8082
