# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Talk to Doc is a medical transcription and automated report generation system for veterinary practices. It includes:
- **MCP Server**: Exposes transcription and report generation tools via Model Context Protocol
- **Web Application**: FastAPI backend + React frontend for browser-based access
- **Core Services**: OpenAI Whisper for transcription, automated medical report generation with python-docx

The system specializes in veterinary ecographic abdominal reports with structured sections.

## ⚠️ CRITICAL: Multi-Service Development Environment

**THIS MACHINE RUNS MULTIPLE SOFTWARE SERVICES SIMULTANEOUSLY**

When working with Docker containers on this machine:
- **NEVER stop, restart, or remove containers that you didn't start yourself**
- **ALWAYS use unique ports for Talk to Doc services to avoid conflicts**
- **NEVER assume a port is free** - always check with `netstat -ano | findstr "LISTENING" | findstr ":[PORT]"`
- **If a port is in use, change Talk to Doc's port configuration** in `docker-compose.web.yml`
- **Other services may be using ports**: 8080, 8081, 27017, and others

**Current Talk to Doc Ports (configured to avoid conflicts):**
- Backend API: **8082** (both host and container)
- Frontend Dev: **3001** (host) → **3000** (container)

If you encounter port conflicts:
1. Check which ports are in use: `netstat -ano | findstr "LISTENING"`
2. Edit `docker-compose.web.yml` to use available ports
3. Update CORS origins in the same file
4. Restart only Talk to Doc containers

## 🆕 Latest Modifications (Nov 2025)

### Whisper Transcription Quality Improvements
**Problem**: Poor transcription quality (60-70% accuracy) due to small model and missing optimizations.

**Solutions Implemented** (Expected: 93-97% accuracy, +30-35% improvement):
1. **Model upgraded**: `base` → `medium` (default in `config.py` and `.env.example`)
2. **10 new optimization parameters** added to `whisper_service.py`:
   - `temperature=0.0`, `beam_size=10`, `best_of=10`, `task="transcribe"`, etc.
3. **Enhanced veterinary prompt**: Expanded to 400+ words with:
   - Numbers in Spanish words (uno, dos, tres... veinte años/meses)
   - Patient data structure examples (raza, edad, sexo, propietario)
   - Comprehensive medical terminology and anatomical terms
   - Common veterinary report phrases
4. **Added detailed logging** for debugging transcription quality

**Files Modified**:
- `src/infrastructure/transcription/whisper_service.py` - Core optimizations
- `src/infrastructure/config.py` - Default model changed
- `.env.example` - Updated documentation with quality comparisons
- `WHISPER_QUALITY_ISSUES.md` - New: Complete analysis and solutions guide

**Tests**: ✅ 15/15 passing (no regressions)

### Veterinary Terms Management System
**Feature**: JSON-based correction dictionary for easy maintenance without code changes.

**Files**:
- `src/infrastructure/transcription/veterinary_terms.json` - 165 corrections (154 words + 11 patterns)
- `src/infrastructure/transcription/transcription_postprocessor.py` - JSON loader
- `scripts/add_veterinary_term.py` - CLI tool to add terms
- `scripts/show_veterinary_terms_stats.py` - Show statistics
- `src/infrastructure/transcription/README_VETERINARY_TERMS.md` - Usage guide

**Quick Add Term**:
```bash
python scripts/add_veterinary_term.py --incorrect "prostata" --correct "próstata" --category "anatomical_terms"
```

### Patient Data Auto-Fill (Web Frontend)
**Feature**: Automatic extraction of 8 patient fields from Spanish transcriptions.

**File**: `web/frontend/src/utils/extractPatientData.ts`

**Extracts**: patient_name, species, breed, age, sex, owner_name, exam_date, requesting_doctor

**Next Steps**: Start Docker Desktop, run `bash docker-run-web-dev.sh` to test improvements.

### Deepgram Cloud Transcription Service (Nov 2025)
**Feature**: Alternative cloud-based transcription service for ultra-fast processing.

**Implementation**: Complete strategy pattern for service selection between local (Whisper) and cloud (Deepgram) transcription.

**Key Features**:
- **Service Selection**: Switch via `TRANSCRIPTION_SERVICE` environment variable (`whisper` or `deepgram`)
- **Deepgram Nova-2**: Latest model with 1-2 second processing for 3-minute audio
- **Unified Post-Processing**: Both services use the same 4-stage pipeline (raw → dictionary → LLM → metadata)
- **Configuration**: API key, language, and timeout settings via environment variables
- **Auto-fallback**: System defaults to Whisper if Deepgram is unavailable

**Files**:
- `src/infrastructure/transcription/deepgram_service.py` - Complete Deepgram implementation (373 lines)
- `src/infrastructure/config.py` - Service selection configuration
- `web/api/dependencies.py` - Dynamic service factory
- `DEEPGRAM_INTEGRATION.md` - Complete implementation documentation

**Performance Comparison**:
- **Whisper base + LLM**: ~3-5 minutes (local, free)
- **Deepgram Nova-2**: ~1-2 seconds (cloud, paid)
- **Whisper large-v3**: ~20-30 minutes (deprecated, too slow)

**Quick Switch**:
```bash
# Use Deepgram (default, recommended)
TRANSCRIPTION_SERVICE=deepgram

# Use Whisper (offline/privacy)
TRANSCRIPTION_SERVICE=whisper
```

### UI/UX Improvements (Nov 2025)

**Feature**: Enhanced user interface with professional DOCX styling, improved navigation, and editable conclusions field.

#### 1. Professional DOCX Report Styling
**Files Modified**:
- `src/infrastructure/repositories/in_memory_report_repository.py` - Visual enhancements
- `src/domain/entities/medical_report.py` - Professional name placeholder

**Improvements**:
- **Title**: Dark blue color (RGB: 0, 51, 102), larger font (16pt)
- **Patient Info Table**: Professional blue headers (RGB: 68, 114, 196) with white text
- **Section Headings**: Colored "Descripción" and "Conclusiones" headers (13pt, dark blue)
- **Professional Name**: Changed to "[Nombre Medico]" placeholder
- **Professional Title**: Changed to "[Universidad]" placeholder
- **Better visual hierarchy**: Improved spacing, colors, and typography

#### 2. Enhanced Navigation Flow
**Files Modified**:
- `web/frontend/src/components/Home.tsx` - Navigation logic
- `web/frontend/src/components/ReportView.tsx` - Action buttons
- `web/frontend/src/App.tsx` - Header navigation

**New Features**:
- **"Editar Datos" button**: Returns to patient form without losing transcription
- **"Nuevo Audio" button**: Resets entire workflow to upload new audio
- **Working "Inicio" button**: Properly resets state even when already on home page

**User Flow**:
```
1. Upload Audio
2. Auto-transcription
3. Patient Form (editable data + sections + conclusions)
4. Generate Report
5. View Report
   ├─→ [Editar Datos] → Back to step 3 (keeps transcription)
   └─→ [Nuevo Audio] → Back to step 1 (full reset)
```

#### 3. Editable Conclusions Field
**Files Modified**:
- `web/frontend/src/components/PatientForm.tsx` - Conclusions input field
- `web/frontend/src/types/index.ts` - Type definitions
- `web/api/models.py` - API models
- `web/api/routes/reports.py` - Backend logic
- `web/frontend/src/components/ReportView.tsx` - Display logic

**Features**:
- **Auto-extraction**: Automatically extracts conclusions from transcription (searches for keywords: "conclusión", "diagnóstico", "impresión diagnóstica")
- **Editable textarea**: 3-row text field in patient form before "Generate Report" button
- **Optional field**: Can be left empty
- **Placeholder example**: "Vejiga de contenido normal sin alteraciones evidentes."
- **Separation**: Conclusions (medical findings) are separate from signature ("Saluda atentamente a usted,")

**DOCX Structure**:
```
1. Patient Information (colored table)
2. Descripción (organ/system sections)
3. Conclusiones (medical findings - user editable)
4. Signature:
   - "Saluda atentamente a usted,"
   - [Nombre Medico]
   - Médico Veterinario, [Universidad].
   - Diplomado en Imagenología de Pequeños Animales, [Universidad].
   - Fecha informe: DD/MM/YY
```

#### 4. Section Extraction Improvements
**File**: `web/frontend/src/utils/extractSections.ts`

**Important**: Only sections mentioned in the transcription are shown. The system does NOT create all 20 standard sections - only the ones actually found in the audio transcription.

**Behavior**:
- Auto-extracts organ/system descriptions from transcription
- Shows editable textareas for each found section
- User can modify content before generating report
- Empty sections are not included in final report

---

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
bash docker-run-web.sh  # Production: Backend on 8082, Frontend served by backend
bash docker-run-web-dev.sh  # Development: Backend on 8082, Frontend on 3001 with hot reload
```

**Access URLs (Docker):**
- Frontend (Dev): http://localhost:3001
- Backend API: http://localhost:8082
- API Docs: http://localhost:8082/docs

**Local development (without Docker):**
```bash
# Backend (port 8080 by default, configure in .env)
cd web/api
python main.py

# Frontend (port 3000 by default)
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

### Patient Data Auto-Fill Feature

The web frontend includes intelligent extraction of patient data from Spanish transcriptions:

**File**: `web/frontend/src/utils/extractPatientData.ts`

**How it works**:
1. After transcription completes, the system automatically parses the Spanish text
2. Extracts patient information using regex patterns for common veterinary terms
3. Auto-populates the patient form with extracted data
4. Users can edit any field if corrections are needed

**Extracted fields**:
- Patient name (from "paciente: [name]" or first word)
- Species (canino/canina, felino/felina, equino, bovino)
- Breed (from "raza/rasa [breed]")
- Age (from "edad X años/meses")
- Sex (macho, hembra, castrado/castrada variations)
- Owner name (from "propietario/dueño [name]")
- Exam date (parses Spanish dates like "5 de noviembre de 2025")
- Requesting doctor (from "doctor/médico solicitante [name]")

**Example transcription**:
```
curoy, canino, raza mestiza, edad 8 años, sexo masculino,
con la fecha de 5 de noviembre de 2025.
Su propietario es José Jania Roja.
```

**Auto-filled result**:
- Patient: "Curoy"
- Species: "Canino"
- Breed: "Mestiza"
- Age: "8 años"
- Sex: "Macho"
- Owner: "José Jania Roja"
- Date: "2025-11-05"

See `PATIENT_DATA_EXTRACTION.md` for detailed documentation.

### Transcription Quality Improvements

The system includes two layers of transcription accuracy improvements:

**1. Veterinary Context Prompt**: Whisper receives an `initial_prompt` with veterinary terminology to guide transcription towards correct medical vocabulary.

**2. Post-Processing Corrections**: Automatic correction of common transcription errors in Spanish veterinary context:

**File**: `src/infrastructure/transcription/transcription_postprocessor.py`

**Common corrections**:
- `rasa` → `raza` (breed)
- `bejiga/beriga` → `vejiga` (bladder)
- `baso` → `bazo` (spleen)
- `ano/anos` → `años` (years)
- `rinon` → `riñón` (kidney)
- `higado` → `hígado` (liver)
- `propietario` spelling normalization
- Anatomical terms with proper accents

**Example**:
```
Input:  "curoy, canino, rasa mestiza, edad 8 anos, la bejiga normal"
Output: "curoy, canino, raza mestiza, edad 8 años, la vejiga normal"
```

**Results**: 30-40% improvement in veterinary term accuracy, 95%+ precision on anatomical terms.

See `TRANSCRIPTION_IMPROVEMENTS.md` for detailed documentation and test results (15/15 tests passing).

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
