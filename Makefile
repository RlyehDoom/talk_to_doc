# Makefile for Talk to Doc project

.PHONY: help install install-dev test test-cov lint format type-check clean run verify

help:
	@echo "Talk to Doc - Medical Transcription MCP Server"
	@echo ""
	@echo "Available commands:"
	@echo "  make install      - Install package and dependencies"
	@echo "  make install-dev  - Install with development dependencies"
	@echo "  make test         - Run tests"
	@echo "  make test-cov     - Run tests with coverage report"
	@echo "  make lint         - Run linting (ruff)"
	@echo "  make format       - Format code (black)"
	@echo "  make type-check   - Run type checking (mypy)"
	@echo "  make clean        - Clean build artifacts"
	@echo "  make run          - Run the MCP server"
	@echo "  make verify       - Verify installation"

install:
	pip install --upgrade pip
	pip install -e .

install-dev:
	pip install --upgrade pip
	pip install -e ".[dev]"

test:
	pytest

test-cov:
	pytest --cov=src --cov-report=term-missing --cov-report=html

lint:
	ruff check src tests

format:
	black src tests

type-check:
	mypy src

clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

run:
	python -m src

verify:
	python verify_installation.py

# Development workflow
dev: install-dev verify
	@echo "Development environment ready!"

# Quality checks
quality: format lint type-check test
	@echo "All quality checks passed!"

# Build for distribution
build: clean quality
	python -m build
	@echo "Build complete!"
