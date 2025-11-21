#!/bin/bash
# Development entrypoint script
# Runs backend and frontend in development mode with hot reload

set -e

echo "========================================="
echo "Starting Talk to Doc Development Server"
echo "========================================="

# Extract host from LLM_METADATA_OLLAMA_URL or use default
OLLAMA_HOST=$(echo ${LLM_METADATA_OLLAMA_URL:-http://host.docker.internal:11434} | sed 's|http://||' | sed 's|/.*||')

echo "🌐 Using EXTERNAL Ollama at: http://$OLLAMA_HOST"
echo "⏳ Checking connection to external Ollama..."

max_attempts=10
attempt=0
ollama_available=false

while [ $attempt -lt $max_attempts ]; do
    if curl -s http://$OLLAMA_HOST/api/version > /dev/null 2>&1; then
        echo "✅ Connected to external Ollama at $OLLAMA_HOST"
        ollama_available=true

        # Check if required models are available
        if [ "$ENABLE_LLM_POSTPROCESSING" = "true" ] || [ "$ENABLE_LLM_METADATA_EXTRACTION" = "true" ]; then
            echo "📝 Checking required models on external Ollama..."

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
        fi

        break
    fi
    attempt=$((attempt + 1))
    echo "   Attempt $attempt/$max_attempts..."
    sleep 2
done

if [ "$ollama_available" = "false" ]; then
    echo "⚠️  Could not connect to external Ollama at $OLLAMA_HOST"
    echo "⚠️  LLM features will be disabled. Make sure Ollama is running on your host machine."
    echo "    Run: ollama serve"
fi

# Start frontend dev server in background
echo "========================================="
echo "Starting Vite dev server on port 3000..."
cd /app/web/frontend
npm run dev -- --host &
VITE_PID=$!

# Go back to app root
cd /app

# Wait a bit for Vite to start
sleep 3

echo "Starting FastAPI server on port 8082..."
# Start backend with reload
python -m uvicorn web.api.main:app --host 0.0.0.0 --port 8082 --reload &
UVICORN_PID=$!

echo "========================================="
echo "Development servers started!"
echo "Frontend: http://localhost:3000 (or 3001 on host)"
echo "Backend:  http://localhost:8082"
echo "Ollama:   External at $OLLAMA_HOST"
echo "========================================="

# Wait for all processes
wait $VITE_PID $UVICORN_PID
