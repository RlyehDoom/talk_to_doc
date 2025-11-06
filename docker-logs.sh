#!/bin/bash
# View logs for Talk to Doc MCP Server

set -e

echo "========================================"
echo "Talk to Doc MCP Server Logs"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running!"
    echo "Please start Docker and try again."
    exit 1
fi

echo "Press Ctrl+C to exit"
echo ""

# Follow logs
docker logs talk-to-doc-mcp -f
