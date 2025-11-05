#!/bin/bash
# Run tests in Docker container

set -e

echo "========================================"
echo "Running Tests in Docker"
echo "========================================"
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "ERROR: Docker is not running!"
    echo "Please start Docker and try again."
    exit 1
fi

# Create coverage directory
mkdir -p coverage

# Check if image exists
if ! docker images talk-to-doc:dev -q | grep -q .; then
    echo "Development image not found. Building..."
    ./docker-build.sh
fi

echo "Running tests..."
echo ""
docker-compose --profile test run --rm test-runner

echo ""
echo "========================================"
echo "Tests completed successfully!"
echo "========================================"
echo ""
echo "Coverage report: $(pwd)/coverage/index.html"
