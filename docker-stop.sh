#!/bin/bash
# Stop Talk to Doc Docker containers

set -e

echo "========================================"
echo "Stopping Talk to Doc Containers"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running!"
    echo "Please start Docker and try again."
    exit 1
fi

echo "Stopping containers..."
docker-compose down

echo ""
echo "========================================"
echo "Containers stopped successfully!"
echo "========================================"
echo ""
echo "To start again:"
echo "  Production:  bash docker-run.sh"
echo "  Development: bash docker-run-dev.sh"
echo "  Web app:     bash docker-run-web.sh"
echo ""
