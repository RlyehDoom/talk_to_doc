#!/bin/bash
# Build Docker images for Talk to Doc MCP Server

set -e

echo "========================================"
echo "Building Talk to Doc Docker Images"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running!"
    echo "Please start Docker and try again."
    exit 1
fi

# Build production image
echo "[1/2] Building production image..."
docker build -t talk-to-doc:latest --target production .
echo "✓ Production image built successfully"

# Build development image
echo ""
echo "[2/2] Building development image..."
docker build -t talk-to-doc:dev --target development .
echo "✓ Development image built successfully"

echo ""
echo "========================================"
echo "Build completed successfully!"
echo "========================================"
echo ""
echo "Available images:"
docker images | grep talk-to-doc

echo ""
echo "Next steps:"
echo "  - Run production: ./docker-run.sh"
echo "  - Run development: ./docker-run-dev.sh"
echo "  - Run tests: ./docker-test.sh"
