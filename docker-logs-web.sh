#!/bin/bash
# View logs for Talk to Doc Web Application

set -e

echo "========================================"
echo "Talk to Doc Web Application Logs"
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
docker logs talk-to-doc-web -f
