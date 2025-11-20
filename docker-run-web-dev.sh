#!/bin/bash
# Run Talk to Doc Web Application in development mode

set -e

echo "========================================"
echo "Starting Talk to Doc Web (Development)"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running!"
    echo "Please start Docker and try again."
    exit 1
fi

# Create necessary directories
mkdir -p data/uploads logs

# Check for .env.dev
if [ -f ".env.dev" ]; then
    echo "Loading development environment from .env.dev..."
    # Use --env-file to properly load environment variables
    docker compose -f docker-compose.web.yml --profile dev --env-file .env.dev up -d web-dev
else
    echo "WARNING: .env.dev not found! Create it with your DEEPGRAM_API_KEY"
    echo "Starting development container with default values..."
    docker compose -f docker-compose.web.yml --profile dev up -d web-dev
fi

echo ""
echo "========================================"
echo "Development Mode Active!"
echo "========================================"
echo ""
echo "Frontend: http://localhost:3001 (with hot reload)"
echo "Backend:  http://localhost:8082 (with auto-reload)"
echo ""
echo "Container name: talk-to-doc-web-dev"
echo ""
echo "Useful commands:"
echo "  View logs:    docker logs talk-to-doc-web-dev -f"
echo "  Stop server:  docker compose -f docker-compose.web.yml --profile dev down"
echo "  Shell access: docker exec -it talk-to-doc-web-dev /bin/bash"
echo ""
echo "Code changes will automatically reload!"
echo ""
