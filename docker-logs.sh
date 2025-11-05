#!/bin/bash
# View logs for Talk to Doc MCP Server

set -e

echo "========================================"
echo "Talk to Doc MCP Server Logs"
echo "========================================"
echo ""
echo "Press Ctrl+C to exit"
echo ""

# Follow logs
docker logs talk-to-doc-mcp -f
