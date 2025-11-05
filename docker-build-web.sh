#!/bin/bash
# Build Docker images for Talk to Doc Web Application

set -e

echo "========================================"
echo "Building Talk to Doc Web App"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running!"
    echo "Please start Docker and try again."
    exit 1
fi

# Build web application image
echo "Building web application image..."
docker compose -f docker-compose.web.yml build web-app

echo ""
echo "========================================"
echo "Build completed successfully!"
echo "========================================"
echo ""
echo "Available images:"
docker images | grep talk-to-doc-web

echo ""
echo "Next steps:"
echo "  - Run production: bash docker-run-web.sh"
echo "  - Run development: bash docker-run-web-dev.sh"
echo "  - View logs: bash docker-logs-web.sh"
echo ""
