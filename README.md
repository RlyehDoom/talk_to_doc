# Talk to Doc

Medical audio transcription and automated report generation system for veterinary practices.

## Overview

Talk to Doc is a production-ready system that combines OpenAI Whisper for audio transcription with automated medical report generation. It provides two interfaces:

- **MCP Server**: Model Context Protocol server for integration with Claude Code and other MCP clients
- **Web Application**: FastAPI backend + React frontend for browser-based access

### Key Features

- Audio transcription using OpenAI Whisper (supports multiple formats: MP3, WAV, M4A, FLAC, OGG)
- Automated extraction and structuring of medical findings into standardized veterinary reports
- Export to professionally formatted Word documents (DOCX)
- Multi-language support (primary: Spanish, auto-detection available)
- Clean Architecture with SOLID principles for maintainability and extensibility

## Quick Start

### Prerequisites

- Docker Desktop (Windows/macOS) or Docker Engine (Linux)
- Docker Compose V2
- 4GB RAM minimum (8GB recommended)
- 10GB free disk space

### Run with Docker (Recommended)

**MCP Server:**
```bash
# Build and run
bash docker-build.sh
bash docker-run.sh

# View logs
bash docker-logs.sh
```

**Web Application (Development):**
```bash
# Build and run
bash docker-build-web.sh
bash docker-run-web-dev.sh

# Access at http://localhost:3001 (frontend)
# Backend at http://localhost:8082
# API docs at http://localhost:8082/docs
```

**Web Application (Production):**
```bash
# Build and run
bash docker-build-web.sh
bash docker-run-web.sh

# Access at http://localhost:8082
# API docs at http://localhost:8082/docs
```

## Production Deployment

### Deploy to Remote Linux Server

Deploy Talk to Doc to a production Linux server with **full automated installation** including Docker, Nginx, and firewall configuration.

**🚀 One-Line Installation (Recommended):**
```bash
curl -fsSL https://raw.githubusercontent.com/RlyehDoom/talk_to_doc/main/install-production.sh | sudo bash
```

**What the installer does:**
- ✅ Detects OS (Ubuntu, Debian, CentOS, RHEL)
- ✅ Installs Docker and Docker Compose (if not present)
- ✅ Pulls the latest Docker image from Docker Hub
- ✅ Starts Docker container on localhost:8082
- ✅ Generates Nginx location directives for easy integration
- ✅ Sets up automatic CORS for the server
- ✅ Runs health checks to verify installation

**After installation:**
1. The Docker container runs on `localhost:8082` (not exposed to internet)
2. You need to add the generated Nginx locations to your existing configuration
3. Configuration file: `/opt/talk-to-doc/nginx-locations.conf`

**Add to your existing Nginx server block:**
```nginx
server {
    listen 80;
    listen 443 ssl;
    server_name yourdomain.com;

    # ... your existing SSL configuration ...

    # Include Talk to Doc locations
    include /opt/talk-to-doc/nginx-locations.conf;

    # ... rest of your configuration ...
}
```

**Access after Nginx configuration:**
```
https://yourdomain.com/talk-to-doc
https://yourdomain.com/talk-to-doc-api/health
```

**Manual Install:**

If you prefer manual installation or need more control:

```bash
# Create directory
sudo mkdir -p /opt/talk-to-doc && cd /opt/talk-to-doc

# Download docker-compose
sudo curl -fsSL https://raw.githubusercontent.com/RlyehDoom/talk_to_doc/main/docker-compose.production.yml -o docker-compose.yml

# Download environment config
sudo curl -fsSL https://raw.githubusercontent.com/RlyehDoom/talk_to_doc/main/.env.production -o .env

# Edit configuration
sudo nano .env  # Update CORS_ORIGINS with your domain

# Start service
sudo docker compose up -d
```

**📖 Complete installation guide:** See [INSTALLATION.md](INSTALLATION.md) for detailed instructions including HTTPS setup, custom domains, and troubleshooting.

### Publish to Docker Hub

If you want to publish your own version to Docker Hub:

```bash
# Set your Docker Hub username
export DOCKER_USERNAME=your-dockerhub-username

# Build and publish
bash docker-publish.sh

# Or manually
docker build -f Dockerfile.web -t $DOCKER_USERNAME/talk-to-doc-web:latest --target production .
docker login
docker push $DOCKER_USERNAME/talk-to-doc-web:latest
```

**Development mode (with hot reload):**
```bash
bash docker-run-web-dev.sh
# Frontend: http://localhost:3000
# Backend: http://localhost:8080
```

### Local Installation

For local development without Docker, see [INSTALLATION_NOTES.md](INSTALLATION_NOTES.md).

## Architecture

The project follows Clean Architecture with clear separation of concerns:

```
┌─────────────────────────────────────┐
│   Presentation Layer                │
│   (MCP Server / FastAPI Web API)    │
├─────────────────────────────────────┤
│   Infrastructure Layer              │
│   (Whisper, DOCX, Repositories)     │
├─────────────────────────────────────┤
│   Application Layer                 │
│   (Use Cases, Service Interfaces)   │
├─────────────────────────────────────┤
│   Domain Layer                      │
│   (Entities, Value Objects, Rules)  │
└─────────────────────────────────────┘
```

**Key architectural patterns:**
- Repository Pattern for data access abstraction
- Dependency Injection for loose coupling
- Strategy Pattern for interchangeable services
- Async/await throughout for optimal performance

**Project structure:**
```
talk_to_doc/
├── src/
│   ├── domain/              # Core business logic (entities, value objects)
│   ├── application/         # Use cases and service interfaces
│   ├── infrastructure/      # External implementations (Whisper, DOCX)
│   └── presentation/        # MCP server interface
├── web/
│   ├── api/                 # FastAPI backend
│   │   ├── routes/          # REST endpoints
│   │   ├── main.py          # FastAPI app
│   │   ├── models.py        # Request/response models
│   │   └── dependencies.py  # Dependency injection
│   └── frontend/            # React + TypeScript frontend
│       ├── src/
│       │   ├── components/  # React components
│       │   ├── services/    # API client
│       │   └── types/       # TypeScript definitions
│       └── package.json
├── tests/                   # Unit and integration tests
└── templates/               # Report templates
```

## Configuration

Create a `.env` file in the project root (or use environment variables):

```env
# Whisper Configuration
WHISPER_MODEL_SIZE=base       # tiny, base, small, medium, large
WHISPER_DEVICE=cpu            # cpu or cuda (if GPU available)
WHISPER_LANGUAGE=es           # Default language (ISO 639-1)

# Web API Configuration (for web app)
API_HOST=0.0.0.0
API_PORT=8080
API_MAX_UPLOAD_SIZE_MB=100
API_CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# Logging
LOG_LEVEL=INFO                # DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_FORMAT=json               # json or console
```

**Model selection:** Choose based on speed vs. accuracy trade-off:
- `tiny`: Fastest, ~1GB RAM
- `base`: Good balance, ~1GB RAM (recommended)
- `small`: Better accuracy, ~2GB RAM
- `medium`: High accuracy, ~5GB RAM
- `large`: Best accuracy, ~10GB RAM

**GPU acceleration:** To enable GPU (requires CUDA):
```bash
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
# Set in .env: WHISPER_DEVICE=cuda
```

## Usage

### MCP Server

The MCP server provides the following tools:

1. **transcribe_audio** - Transcribe audio files to text
2. **generate_medical_report** - Generate structured medical report from transcription
3. **export_report_to_docx** - Export report to Word document
4. **list_transcriptions** - List all saved transcriptions
5. **list_reports** - List all saved medical reports

Configure in your MCP client:
```json
{
  "mcpServers": {
    "medical-transcription": {
      "command": "python",
      "args": ["-m", "src"],
      "cwd": "/path/to/talk_to_doc",
      "env": {
        "WHISPER_MODEL_SIZE": "base",
        "WHISPER_DEVICE": "cpu",
        "LOG_LEVEL": "INFO"
      }
    }
  }
}
```

### Web Application

The web application provides a complete UI workflow:

1. **Upload** - Drag & drop audio file (MP3, WAV, M4A, etc.)
2. **Transcribe** - Automatic transcription with Whisper
3. **Patient Info** - Fill in patient details (name, species, breed, age, etc.)
4. **Generate Report** - AI extracts medical findings into structured report
5. **Download** - Export as DOCX for editing/printing

**API Endpoints:**

When deployed with the automated installer, the API is accessible at `/talk-to-doc-api` to avoid conflicts with other applications:

- `POST /talk-to-doc-api/upload` - Upload audio file
- `POST /talk-to-doc-api/transcribe/{file_id}` - Transcribe audio
- `POST /talk-to-doc-api/reports` - Generate medical report
- `GET /talk-to-doc-api/reports/{report_id}` - Get report
- `GET /talk-to-doc-api/reports/{report_id}/download` - Download DOCX
- `GET /talk-to-doc-api/health` - Health check

**Note:** When running locally with Docker, the API is at `/api` (port 8082).

Full API documentation available at `/docs` (Swagger UI) and `/redoc` when running.

## Development

### Setup Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install with dev dependencies
pip install -e ".[dev]"

# Verify installation
python verify_installation.py
```

### Running Tests

```bash
# Run all tests
pytest

# With coverage
pytest --cov=src --cov-report=html

# Run specific test
pytest tests/unit/test_value_objects.py -v
```

### Code Quality

```bash
# Format code
black src tests web

# Lint
ruff check src tests web

# Type check
mypy src

# Run all checks
make quality  # or manually: black + ruff + mypy + pytest
```

### Common Development Commands

```bash
# MCP Server
python -m src

# Web API (with reload)
cd web/api && python main.py

# Frontend dev server
cd web/frontend && npm run dev

# Build frontend for production
cd web/frontend && npm run build

# Run tests with Docker
bash docker-test.sh
```

## Report Structure

The system generates standardized veterinary ecographic abdominal reports with 20 sections:

- Patient information (name, species, breed, age, sex, owner, exam date)
- Examination findings (bladder, kidneys, liver, spleen, reproductive, GI tract, etc.)
- Conclusions and recommendations

Reports are structured in Spanish following veterinary medical standards.

## Production Deployment

For production use, consider:

1. **Database** - Replace in-memory repositories with PostgreSQL/MongoDB
2. **File Storage** - Use S3 or similar for audio files and reports
3. **Authentication** - Implement OAuth2/JWT for web API
4. **HTTPS** - Use reverse proxy (nginx/traefik) with SSL certificates
5. **Monitoring** - Add Prometheus metrics and health checks
6. **Scaling** - Deploy multiple instances behind load balancer
7. **Secrets Management** - Use proper secrets management (not .env files)

## Troubleshooting

Common issues and solutions are documented in [INSTALLATION_NOTES.md](INSTALLATION_NOTES.md).

Quick fixes:

**FFmpeg not found:**
```bash
# Windows: choco install ffmpeg
# macOS: brew install ffmpeg
# Linux: sudo apt-get install ffmpeg
```

**Port 8080 already in use:**
```bash
# Change port in .env
API_PORT=8081
```

**Dependencies issues:**
```bash
bash fix-dependencies.sh
```

**View logs:**
```bash
# MCP Server
bash docker-logs.sh

# Web Application
bash docker-logs-web.sh
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for new functionality
4. Ensure all tests pass (`pytest`)
5. Ensure code quality checks pass (`make quality`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## License

MIT License - See LICENSE file for details.

## Acknowledgments

- [OpenAI Whisper](https://github.com/openai/whisper) for speech recognition
- [Anthropic MCP](https://modelcontextprotocol.io/) for the Model Context Protocol
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [python-docx](https://python-docx.readthedocs.io/) for document generation
