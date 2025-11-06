#!/bin/bash
# Run Talk to Doc Web Application in production mode

set -e

echo "========================================"
echo "Starting Talk to Doc Web Application"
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

# Check if image exists
if ! docker images talk-to-doc-web:latest -q | grep -q .; then
    echo "Image not found. Building..."
    bash docker-build-web.sh
fi

echo "Starting container..."
docker compose -f docker-compose.web.yml up -d web-app

echo ""
echo "========================================"
echo "Web Application is running!"
echo "========================================"
echo ""
echo "Access the application at: http://localhost:8082"
echo "Container name: talk-to-doc-web"
echo ""
echo "Useful commands:"
echo "  View logs:    bash docker-logs-web.sh"
echo "  Stop server:  docker compose -f docker-compose.web.yml down"
echo "  Shell access: docker exec -it talk-to-doc-web /bin/bash"
echo ""
echo "API Documentation:"
echo "  Swagger UI: http://localhost:8082/docs"
echo "  ReDoc:      http://localhost:8082/redoc"
echo ""
