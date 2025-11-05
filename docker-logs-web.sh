#!/bin/bash
# View logs for Talk to Doc Web Application

set -e

echo "========================================"
echo "Talk to Doc Web Application Logs"
echo "========================================"
echo ""
echo "Press Ctrl+C to exit"
echo ""

# Follow logs
docker logs talk-to-doc-web -f
