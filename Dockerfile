# Multi-stage Dockerfile for Talk to Doc MCP Server
# Stage 1: Base image with dependencies
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Create app directory
WORKDIR /app

# Stage 2: Dependencies installation
FROM base as dependencies

# Copy dependency files
COPY pyproject.toml README.md ./

# Install CPU-only PyTorch first (much faster than CUDA version)
# This installs ~500MB instead of ~2GB and speeds up builds significantly
RUN pip install --upgrade pip setuptools wheel && \
    pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu

# Install Python dependencies
RUN pip install -e .

# Stage 3: Production image
FROM base as production

# Copy installed packages from dependencies stage
COPY --from=dependencies /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=dependencies /usr/local/bin /usr/local/bin

# Copy application code
COPY src/ ./src/
COPY templates/ ./templates/
COPY config/ ./config/
COPY examples/ ./examples/
COPY pyproject.toml README.md ./

# Create necessary directories
RUN mkdir -p /app/data /app/logs /app/cache

# Set permissions
RUN chmod -R 755 /app

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Expose MCP server port (if needed for future HTTP transport)
EXPOSE 8080

# Default command - run MCP server
CMD ["python", "-m", "src"]

# Stage 4: Development image with additional tools
FROM production as development

# Install development dependencies
RUN pip install \
    pytest \
    pytest-cov \
    pytest-asyncio \
    black \
    ruff \
    mypy \
    ipython

# Copy tests
COPY tests/ ./tests/

# Override command for development
CMD ["python", "-m", "src"]
