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

    # Create simple override - only image and extra_hosts
    # All environment variables will be loaded via --env-file .env.production
    cat > docker-compose.override.yml << EOF
version: '3.8'
services:
  web-app:
    image: $FULL_IMAGE:latest
    build: null
    extra_hosts:
      - "host.docker.internal:host-gateway"
EOF

    # Extract and show LLM_METADATA_MODEL from .env.production
    LLM_MODEL_VALUE=$(grep "^LLM_METADATA_MODEL=" .env.production | cut -d'=' -f2)
    echo -e "${GREEN}✓ Production environment variables will be loaded from .env.production (including LLM_METADATA_MODEL=${LLM_MODEL_VALUE})${NC}"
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
