#!/bin/bash
# Run Talk to Doc MCP Server in development mode

set -e

echo "========================================"
echo "Starting Talk to Doc MCP Server (DEV)"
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
if ! docker images talk-to-doc:dev -q | grep -q .; then
    echo "Development image not found. Building..."
    ./docker-build.sh
fi

echo "Starting development container..."
docker-compose --profile dev up -d mcp-dev

echo ""
echo "========================================"
echo "MCP Server (DEV) is running!"
echo "========================================"
echo ""
echo "Container name: talk-to-doc-dev"
echo ""
echo "Development features:"
echo "  - Source code hot reload"
echo "  - Debug logging enabled"
echo "  - Development tools installed"
echo ""
echo "Useful commands:"
echo "  View logs:    docker logs talk-to-doc-dev -f"
echo "  Stop server:  docker stop talk-to-doc-dev"
echo "  Shell access: docker exec -it talk-to-doc-dev /bin/bash"
echo "  Run tests:    docker exec -it talk-to-doc-dev pytest"
