# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Talk to Doc is a medical transcription and automated report generation system for veterinary practices. It includes:
- **MCP Server**: Exposes transcription and report generation tools via Model Context Protocol
- **Web Application**: FastAPI backend + React frontend for browser-based access
- **Core Services**: OpenAI Whisper for transcription, automated medical report generation with python-docx

The system specializes in veterinary ecographic abdominal reports with structured sections.

## Architecture

This codebase follows **Clean Architecture** with strict dependency rules: dependencies point inward, inner layers never depend on outer layers.

### Layer Structure

```
Domain (innermost)
  ↑
Application (use cases, service interfaces)
  ↑
Infrastructure (Whisper, DOCX, repositories, config)
  ↑
Presentation (MCP server, FastAPI web API)
```

**Key principle**: Domain layer has zero external dependencies (pure Python). Application layer depends only on domain. Infrastructure can depend on all inner layers.

### Repository Pattern

All data access goes through repository interfaces defined in domain layer (`src/domain/repositories/`) with implementations in infrastructure layer (`src/infrastructure/repositories/`). Current implementations are in-memory; swap for database implementations in production.

### Dependency Injection

Use cases receive dependencies via constructor injection. The MCP server (`src/presentation/mcp_server.py`) and web API (`web/api/main.py`) wire up all dependencies.

## Common Commands

### Development Setup

```bash
# Install with development dependencies
pip install -e ".[dev]"

# Or use Makefile
make install-dev

# Verify installation
python verify_installation.py
```

### Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Or use Makefile
make test
make test-cov

# Run specific test file
pytest tests/unit/test_value_objects.py
```

### Code Quality

```bash
# Format code (required before commits)
black src tests
# Or: make format

# Lint code
ruff check src tests
# Or: make lint

# Type check
mypy src
# Or: make type-check

# Run all quality checks
make quality
```

### Running the MCP Server

```bash
# Direct execution
python -m src

# Or use Makefile
make run
```

### Running the Web Application

**With Docker (recommended):**
```bash
# Build and run
bash docker-build-web.sh
bash docker-run-web.sh
```

**Local development:**
```bash
# Backend (port 8080)
cd web/api
python main.py

# Frontend (port 3000)
cd web/frontend
npm install
npm run dev
```

### Docker Commands

```bash
# MCP Server only
bash docker-build.sh
bash docker-run.sh
bash docker-stop.sh
bash docker-logs.sh

# Web application
bash docker-build-web.sh      # Build
bash docker-run-web.sh        # Production mode
bash docker-run-web-dev.sh    # Development mode with hot reload
bash docker-logs-web.sh       # View logs
```

## Key Architectural Patterns

### Adding New Features

When adding features that touch medical data or reports:

1. **Start in domain layer**: Define entities, value objects, or update existing ones in `src/domain/`
2. **Define interfaces**: Add repository or service interfaces in domain layer
3. **Create use case**: Implement business workflow in `src/application/use_cases/`
4. **Implement infrastructure**: Add concrete implementations in `src/infrastructure/`
5. **Expose via presentation**: Add MCP tool or web API endpoint

### Entities vs Value Objects

- **Entities** (`src/domain/entities/`): Have identity (UUID), mutable lifecycle, can be compared by ID
  - `Transcription`: Manages audio transcription with segments
  - `MedicalReport`: Manages patient info and report sections

- **Value Objects** (`src/domain/value_objects/`): Immutable (frozen dataclasses), compared by value
  - `PatientInfo`: Patient demographics
  - `ReportSection`: Individual report section
  - `TranscriptionSegment`: Time-bounded text segment

### Error Handling

All exceptions are domain-specific and defined in `src/domain/exceptions.py`. Presentation layer catches and translates to user-friendly messages.

Never expose internal errors to users. Catch at boundaries and log with context using structlog.

### Async Throughout

All I/O operations are async. Use `async def` for any function doing file I/O, network calls, or calling other async functions. Repository methods are async to support future database implementations.

## Critical Files

### Configuration
- `src/infrastructure/config.py`: All environment variables via pydantic-settings
- `.env`: Environment configuration (not in git, use `.env.example` as template)

### MCP Server Entry Point
- `src/__main__.py`: Server startup
- `src/presentation/mcp_server.py`: MCP tool definitions and request handling

### Web Application Entry Points
- `web/api/main.py`: FastAPI application
- `web/api/routes/`: API endpoints (health, upload, transcription, reports)
- `web/frontend/src/App.tsx`: React main component

### Core Services
- `src/infrastructure/transcription/whisper_service.py`: Whisper integration
- `src/infrastructure/document_processing/docx_report_service.py`: Report parsing and DOCX generation

### Use Cases
- `src/application/use_cases/transcribe_audio.py`: Audio transcription workflow
- `src/application/use_cases/generate_medical_report.py`: Report generation workflow
- `src/application/use_cases/export_report_to_docx.py`: DOCX export workflow

## Testing Strategy

### Test Organization
- `tests/unit/`: Unit tests for domain layer (value objects, entities, business rules)
- `tests/integration/`: Tests for use cases and service integrations
- Coverage requirement: >80%

### Mocking
- Mock external services (Whisper, file I/O) in tests
- Use in-memory repositories for testing (already provided)
- Inject mocks via constructor parameters

### Running Specific Tests
```bash
# Single test file
pytest tests/unit/test_value_objects.py

# Single test function
pytest tests/unit/test_value_objects.py::test_patient_info_valid_creation

# With verbose output
pytest -v tests/unit/
```

## Report Structure

The system generates standardized veterinary ecographic abdominal reports with 20 predefined sections:
1. Vejiga (Bladder)
2. Uretra (Urethra)
3. Reproductivo (Reproductive)
4. Bazo (Spleen)
5-20. [Other organs - see `src/domain/value_objects/report_section.py`]

Report sections are extracted from transcription text using pattern matching in `DocxReportService`.

## Environment Variables

Key environment variables (see `src/infrastructure/config.py` for complete list):

### Whisper Configuration
- `WHISPER_MODEL_SIZE`: tiny, base, small, medium, large (default: base)
- `WHISPER_DEVICE`: cpu or cuda (default: cpu)
- `WHISPER_LANGUAGE`: ISO 639-1 code (default: es)

### Web API Configuration
- `API_HOST`: Host to bind (default: 0.0.0.0)
- `API_PORT`: Port to listen (default: 8080)
- `API_MAX_UPLOAD_SIZE_MB`: Max upload size (default: 100)
- `API_CORS_ORIGINS`: Comma-separated allowed origins

### Logging
- `LOG_LEVEL`: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: INFO)
- `LOG_FORMAT`: json or console (default: json)

## Performance Considerations

### Whisper Model Loading
Model is loaded lazily on first transcription request and cached. Use smaller models (tiny/base) for faster processing or larger models (medium/large) for better accuracy.

### GPU Acceleration
To enable GPU (requires CUDA-capable GPU):
```env
WHISPER_DEVICE=cuda
ENABLE_GPU=true
```

Install PyTorch with CUDA:
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Caching
Transcription repository checks for existing transcriptions by audio path to avoid reprocessing.

## Code Style Requirements

### Python
- **PEP 8** compliance required
- **Type hints** mandatory on all functions
- **Docstrings** in Google style for all public functions/classes
- **Line length**: 100 characters
- **Formatting**: Use Black (`make format`)
- **Linting**: Pass Ruff checks (`make lint`)
- **Type checking**: Pass mypy checks (`make type-check`)

### TypeScript (Frontend)
- **Strict types** enabled
- **Functional components** only (no class components)
- **Hooks** for state management
- **TailwindCSS** for styling

## Production Deployment Considerations

The current implementation uses in-memory repositories. For production:

1. **Replace repositories**: Implement database-backed repositories (PostgreSQL recommended)
2. **File storage**: Use S3 or similar for audio files and generated documents
3. **Secrets management**: Don't use `.env` files, use proper secrets management
4. **Add authentication**: Implement OAuth2/JWT for web API
5. **Enable HTTPS**: Use reverse proxy (nginx/traefik) with SSL certificates
6. **Monitoring**: Add Prometheus metrics and health checks
7. **Scaling**: Deploy multiple instances behind load balancer

## Web Application Architecture

The web app has two components that can run separately or together:

### Backend (FastAPI)
- Location: `web/api/`
- Reuses core domain, application, and infrastructure layers
- Exposes REST API for transcription and report generation
- Serves built frontend as static files in production

### Frontend (React + Vite)
- Location: `web/frontend/`
- TypeScript + React 18
- TailwindCSS styling
- Vite for build tooling
- Communicates with backend via REST API

Both can be run in development mode with hot reload using `bash docker-run-web-dev.sh`.

## FFmpeg Requirement

FFmpeg is required for audio processing by Whisper. Install before running:
- Windows: `choco install ffmpeg`
- macOS: `brew install ffmpeg`
- Linux: `sudo apt-get install ffmpeg`

Verify: `ffmpeg -version`

## Logging

The system uses **structlog** for structured logging. All logs include context (e.g., transcription_id, processing_time).

In development, use console format for readability:
```env
LOG_FORMAT=console
```

In production, use JSON format for log aggregation:
```env
LOG_FORMAT=json
```

Never log sensitive patient information (PII).
