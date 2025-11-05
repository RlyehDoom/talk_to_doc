#!/bin/bash
# Run Talk to Doc MCP Server in production mode

set -e

echo "========================================"
echo "Starting Talk to Doc MCP Server"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running!"
    echo "Please start Docker and try again."
    exit 1
fi

# Create necessary directories
mkdir -p data logs

# Check if image exists
if ! docker images talk-to-doc:latest -q | grep -q .; then
    echo "Image not found. Building..."
    ./docker-build.sh
fi

echo "Starting container..."
docker-compose up -d mcp-server

echo ""
echo "========================================"
echo "MCP Server is running!"
echo "========================================"
echo ""
echo "Container name: talk-to-doc-mcp"
echo ""
echo "Useful commands:"
echo "  View logs:    docker logs talk-to-doc-mcp -f"
echo "  Stop server:  docker stop talk-to-doc-mcp"
echo "  Restart:      docker restart talk-to-doc-mcp"
echo "  Shell access: docker exec -it talk-to-doc-mcp /bin/bash"
echo ""
echo "Data directory: $(pwd)/data"
echo "Logs directory: $(pwd)/logs"
