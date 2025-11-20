#!/bin/bash
# Fast production update script - Always pulls and runs latest image from Docker Hub

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Configuration
DOCKER_USERNAME="${DOCKER_USERNAME:-rlyehdoom}"
IMAGE_NAME="talk-to-doc-web"
FULL_IMAGE="$DOCKER_USERNAME/$IMAGE_NAME"
CONTAINER_NAME="talk-to-doc-web"

echo -e "${BLUE}"
echo "========================================"
echo "  Talk to Doc - Production Update"
echo "========================================"
echo -e "${NC}"
echo ""

# Check if Docker is running
echo -e "${BLUE}[1/6] Checking Docker...${NC}"
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}ERROR: Docker is not running!${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Docker is running${NC}"
echo ""

# Stop existing container
echo -e "${BLUE}[2/5] Stopping existing container...${NC}"
if docker ps -a | grep -q "$CONTAINER_NAME"; then
    docker compose -f docker-compose.web.yml down || docker stop "$CONTAINER_NAME" 2>/dev/null || true
    echo -e "${GREEN}✓ Container stopped${NC}"
else
    echo -e "${YELLOW}No existing container found${NC}"
fi
echo ""

# Pull latest image from Docker Hub (reuses existing layers automatically)
echo -e "${BLUE}[3/5] Pulling latest image from Docker Hub...${NC}"
echo "Image: $FULL_IMAGE:latest"
echo -e "${BLUE}Note: Docker will reuse cached layers and only download changes${NC}"
if docker pull "$FULL_IMAGE:latest"; then
    echo -e "${GREEN}✓ Latest image downloaded (cached layers reused)${NC}"
else
    echo -e "${RED}ERROR: Failed to pull image!${NC}"
    echo "Make sure the image exists on Docker Hub:"
    echo "  https://hub.docker.com/r/$DOCKER_USERNAME/$IMAGE_NAME"
    exit 1
fi
echo ""

# Create necessary directories
echo -e "${BLUE}[4/5] Preparing environment...${NC}"
mkdir -p data/uploads logs
echo -e "${GREEN}✓ Directories ready${NC}"
echo ""

# Start container with latest image
echo -e "${BLUE}[5/5] Starting container with latest image...${NC}"

# Check if .env.production exists and load it
if [ ! -f ".env.production" ]; then
    echo -e "${YELLOW}WARNING: .env.production not found! Using default values from docker-compose.web.yml${NC}"
    # Create basic override (only image)
    cat > docker-compose.override.yml << EOF
version: '3.8'
services:
  web-app:
    image: $FULL_IMAGE:latest
    build: null
    extra_hosts:
      - "host.docker.internal:host-gateway"
EOF
else
    echo -e "${GREEN}✓ Using .env.production for configuration${NC}"

    # Create override with all environment variables from .env.production
    # This ensures .env.production values override docker-compose.web.yml hardcoded values
    cat > docker-compose.override.yml << EOF
version: '3.8'
services:
  web-app:
    image: $FULL_IMAGE:latest
    build: null
    extra_hosts:
      - "host.docker.internal:host-gateway"
    environment:
      # Transcription Service Selection
      - TRANSCRIPTION_SERVICE=${TRANSCRIPTION_SERVICE:-deepgram}

      # Whisper Configuration
      - WHISPER_MODEL_SIZE=${WHISPER_MODEL_SIZE:-small}
      - WHISPER_DEVICE=${WHISPER_DEVICE:-cpu}
      - WHISPER_LANGUAGE=${WHISPER_LANGUAGE:-es}
      - ENABLE_GPU=${ENABLE_GPU:-false}

      # Deepgram Configuration
      - DEEPGRAM_API_KEY=${DEEPGRAM_API_KEY}
      - DEEPGRAM_LANGUAGE=${DEEPGRAM_LANGUAGE:-es}

      # Ollama Configuration
      - USE_INTERNAL_OLLAMA=${USE_INTERNAL_OLLAMA:-false}

      # LLM Post-Processing (Ollama)
      - ENABLE_LLM_POSTPROCESSING=${ENABLE_LLM_POSTPROCESSING:-false}
      - LLM_MODEL=${LLM_MODEL:-llama3.2:1b}
      - LLM_OLLAMA_URL=${LLM_OLLAMA_URL:-http://host.docker.internal:11434}
      - LLM_TIMEOUT=${LLM_TIMEOUT:-30.0}

      # LLM Metadata Extraction (CRITICAL - uses gemma3n:e2b from .env.production)
      - ENABLE_LLM_METADATA_EXTRACTION=${ENABLE_LLM_METADATA_EXTRACTION:-true}
      - LLM_METADATA_MODEL=${LLM_METADATA_MODEL:-gemma3n:e2b}
      - LLM_METADATA_OLLAMA_URL=${LLM_METADATA_OLLAMA_URL:-http://host.docker.internal:11434}
      - LLM_METADATA_TIMEOUT=${LLM_METADATA_TIMEOUT:-120.0}

      # API Configuration
      - API_HOST=${API_HOST:-0.0.0.0}
      - API_PORT=${API_PORT:-8082}
      - API_ENABLE_DOCS=${API_ENABLE_DOCS:-true}
      - API_UPLOAD_DIR=${API_UPLOAD_DIR:-/app/data/uploads}
      - API_MAX_UPLOAD_SIZE_MB=${API_MAX_UPLOAD_SIZE_MB:-100}
      - API_CORS_ORIGINS=${API_CORS_ORIGINS}

      # Logging
      - LOG_LEVEL=${LOG_LEVEL:-INFO}
      - LOG_FORMAT=${LOG_FORMAT:-json}

      # Ollama Keep Alive
      - OLLAMA_KEEP_ALIVE=${OLLAMA_KEEP_ALIVE:--1}
EOF

    # Extract and show LLM_METADATA_MODEL from .env.production
    LLM_MODEL_VALUE=$(grep "^LLM_METADATA_MODEL=" .env.production | cut -d'=' -f2)
    echo -e "${GREEN}✓ Production environment variables loaded (including LLM_METADATA_MODEL=${LLM_MODEL_VALUE})${NC}"
fi

if [ -f ".env.production" ]; then
    # Use --env-file to load .env.production
    if docker compose -f docker-compose.web.yml -f docker-compose.override.yml --env-file .env.production up -d web-app; then
        echo -e "${GREEN}✓ Container started${NC}"
    else
        echo -e "${RED}ERROR: Failed to start container!${NC}"
        rm -f docker-compose.override.yml
        exit 1
    fi
else
    # No .env.production, use defaults
    if docker compose -f docker-compose.web.yml -f docker-compose.override.yml up -d web-app; then
        echo -e "${GREEN}✓ Container started${NC}"
    else
        echo -e "${RED}ERROR: Failed to start container!${NC}"
        rm -f docker-compose.override.yml
        exit 1
    fi
fi

# Clean up override file
rm -f docker-compose.override.yml

echo ""
echo -e "${GREEN}========================================"
echo "  Update Complete!"
echo "========================================${NC}"
echo ""
echo "🎉 Production server updated to latest version"
echo ""
echo "📍 Application running at: http://localhost:8082"
echo "📊 API Documentation:      http://localhost:8082/docs"
echo ""
echo "Useful commands:"
echo "  View logs:        bash docker-logs-web.sh"
echo "  Check status:     docker ps | grep talk-to-doc-web"
echo "  Stop server:      docker compose -f docker-compose.web.yml down"
echo "  Shell access:     docker exec -it $CONTAINER_NAME /bin/bash"
echo ""

# Wait for container to be healthy
echo -e "${BLUE}Waiting for container to be healthy...${NC}"
SECONDS=0
MAX_WAIT=60
while [ $SECONDS -lt $MAX_WAIT ]; do
    if docker ps --filter "name=$CONTAINER_NAME" --filter "health=healthy" | grep -q "$CONTAINER_NAME"; then
        echo -e "${GREEN}✓ Container is healthy and ready!${NC}"
        echo ""
        exit 0
    fi
    echo -n "."
    sleep 2
done

echo ""
echo -e "${YELLOW}⚠ Container started but health check timeout. Check logs:${NC}"
echo "  docker logs $CONTAINER_NAME"
echo ""
