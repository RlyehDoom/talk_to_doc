# Installation Notes

Detailed installation instructions and troubleshooting guide for Talk to Doc.

## Table of Contents

- [Docker Installation](#docker-installation)
- [Local Installation](#local-installation)
- [FFmpeg Installation](#ffmpeg-installation)
- [Troubleshooting](#troubleshooting)
- [Performance Tuning](#performance-tuning)

## Docker Installation

### Prerequisites

- **Docker Desktop** (Windows/macOS) or **Docker Engine** (Linux)
  - Version 20.10 or higher
  - Docker Compose V2
- **Minimum 4GB RAM** (8GB recommended)
- **10GB free disk space** for images and models

### Verify Docker Installation

```bash
# Check Docker version
docker --version
# Expected: Docker version 20.10.x or higher

# Check Docker Compose version
docker compose version
# Expected: Docker Compose version v2.x.x or higher

# Verify Docker is running
docker info
# Should show system information without errors
```

### Installation Steps

**1. Clone the repository:**
```bash
git clone <repository-url>
cd talk_to_doc
```

**2. Build Docker images:**
```bash
# For MCP Server
bash docker-build.sh

# For Web Application
bash docker-build-web.sh
```

The build process will:
- Install all Python dependencies
- Download Whisper model (on first run)
- Build frontend assets (for web app)
- Create optimized production images

**3. Run the application:**

For MCP Server:
```bash
bash docker-run.sh
# Server starts and listens for MCP connections
```

For Web Application:
```bash
bash docker-run-web.sh
# Access at http://localhost:8080
# API docs at http://localhost:8080/docs
```

**4. Verify installation:**
```bash
# Check container status
docker ps | grep talk-to-doc

# View logs
bash docker-logs.sh          # MCP Server
bash docker-logs-web.sh      # Web Application

# Test web app health
curl http://localhost:8080/api/health
```

### Development Mode

Run with hot reload for faster development:

```bash
bash docker-run-web-dev.sh
```

This starts:
- Backend API at `http://localhost:8080` (auto-reload on Python changes)
- Frontend dev server at `http://localhost:3000` (hot module replacement)

Code changes are reflected immediately without rebuilding.

### Docker Commands Reference

```bash
# Build
bash docker-build.sh           # Build MCP server
bash docker-build-web.sh       # Build web application

# Run
bash docker-run.sh             # Run MCP server
bash docker-run-web.sh         # Run web app (production)
bash docker-run-web-dev.sh     # Run web app (development)
bash docker-run-dev.sh         # Run MCP server (development)

# Monitor
bash docker-logs.sh            # View MCP server logs
bash docker-logs-web.sh        # View web app logs

# Stop
bash docker-stop.sh            # Stop all containers
docker compose down            # Alternative stop command

# Clean up
docker system prune -a         # Remove all unused images/containers
docker volume prune            # Remove unused volumes
```

## Local Installation

For development without Docker.

### Prerequisites

- **Python 3.11 or higher**
- **pip** and **virtualenv**
- **Node.js 20+** and **npm** (for web frontend)
- **FFmpeg** (required by Whisper)

### Python Setup

**1. Create virtual environment:**
```bash
python -m venv venv

# Activate
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
```

**2. Upgrade pip:**
```bash
python -m pip install --upgrade pip
```

**3. Install dependencies:**
```bash
# Core dependencies
pip install -e .

# Development dependencies (optional)
pip install -e ".[dev]"

# Web application dependencies (if using web interface)
pip install -r web/requirements.txt
```

**4. Verify installation:**
```bash
python verify_installation.py
```

This will check:
- Python version
- Required packages
- FFmpeg availability
- Whisper model download

### Frontend Setup (Web Application Only)

**1. Navigate to frontend directory:**
```bash
cd web/frontend
```

**2. Install Node dependencies:**
```bash
npm install
```

**3. Build for production:**
```bash
npm run build
```

Or run development server:
```bash
npm run dev
# Access at http://localhost:3000
```

### Running Locally

**MCP Server:**
```bash
python -m src
```

**Web API:**
```bash
cd web/api
python main.py
# Or with uvicorn directly:
uvicorn web.api.main:app --reload --port 8080
```

**Frontend (development):**
```bash
cd web/frontend
npm run dev
```

## FFmpeg Installation

FFmpeg is required for audio processing by Whisper.

### Windows

**Option 1: Using Chocolatey (recommended)**
```bash
choco install ffmpeg
```

**Option 2: Manual installation**
1. Download from https://ffmpeg.org/download.html
2. Extract to `C:\ffmpeg`
3. Add `C:\ffmpeg\bin` to PATH environment variable

### macOS

**Using Homebrew:**
```bash
brew install ffmpeg
```

### Linux

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**CentOS/RHEL:**
```bash
sudo yum install ffmpeg
```

**Arch Linux:**
```bash
sudo pacman -S ffmpeg
```

### Verify FFmpeg Installation

```bash
ffmpeg -version
```

Should output version information. If command not found, ensure FFmpeg is in your PATH.

## Troubleshooting

### Docker Issues

**Problem: Docker daemon not running**
```
Error: Cannot connect to the Docker daemon
```

Solution:
- Windows/macOS: Start Docker Desktop
- Linux: `sudo systemctl start docker`

**Problem: Port already in use**
```
Error: bind: address already in use
```

Solution:
```bash
# Find process using port 8080
# Windows:
netstat -ano | findstr :8080
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:8080 | xargs kill

# Or change port in .env
API_PORT=8081
```

**Problem: Out of disk space**
```
Error: no space left on device
```

Solution:
```bash
# Clean up Docker resources
docker system prune -a
docker volume prune

# Remove old images
docker images | grep talk-to-doc
docker rmi <image-id>
```

**Problem: Build fails with network errors**

Solution:
```bash
# Retry with fresh download
docker compose down
docker system prune -a
bash docker-build.sh
```

### Python/Dependencies Issues

**Problem: Module not found errors**
```
ModuleNotFoundError: No module named 'mcp'
```

Solution:
```bash
# Reinstall dependencies
bash fix-dependencies.sh

# Or manually:
pip install --upgrade pip
pip install -e .
pip install -e ".[dev]"
```

**Problem: Whisper model download fails**

Solution:
```bash
# Set larger timeout
export WHISPER_DOWNLOAD_TIMEOUT=3600

# Try smaller model
# In .env:
WHISPER_MODEL_SIZE=tiny

# Manual download (if needed)
# Models are cached in ~/.cache/whisper/
```

**Problem: Import errors with torch**
```
ImportError: cannot import name 'xxx' from 'torch'
```

Solution:
```bash
# Reinstall torch
pip uninstall torch torchaudio
pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### FFmpeg Issues

**Problem: FFmpeg not found**
```
FileNotFoundError: ffmpeg not found
```

Solution:
```bash
# Verify FFmpeg is installed
ffmpeg -version

# If not found, install (see FFmpeg Installation section above)

# Windows: Ensure FFmpeg is in PATH
# Add to System Environment Variables:
# C:\ffmpeg\bin (or wherever you installed it)
```

**Problem: Audio format not supported**

Solution:
```bash
# Convert audio to supported format first
ffmpeg -i input.xxx -acodec mp3 output.mp3

# Supported formats: mp3, wav, m4a, flac, ogg
```

### Web Application Issues

**Problem: Frontend not loading**
```
404 Not Found on root path
```

Solution:
```bash
# Build frontend
cd web/frontend
npm install
npm run build

# Check build output exists
ls dist/

# For Docker: rebuild
bash docker-build-web.sh
```

**Problem: CORS errors in browser**
```
Access to fetch at 'http://localhost:8080' from origin 'http://localhost:3000' has been blocked by CORS
```

Solution:
```bash
# Add origin to .env
API_CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# Restart server
```

**Problem: Upload fails with 413 Payload Too Large**

Solution:
```bash
# Increase upload size limit in .env
API_MAX_UPLOAD_SIZE_MB=200

# For nginx (if using), also increase:
# client_max_body_size 200M;
```

### Performance Issues

**Problem: Transcription is very slow**

Solutions:
1. Use smaller Whisper model:
```bash
# In .env
WHISPER_MODEL_SIZE=tiny  # or base
```

2. Enable GPU (if available):
```bash
# Install CUDA-enabled PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# In .env
WHISPER_DEVICE=cuda
ENABLE_GPU=true

# Verify GPU is detected
python -c "import torch; print(torch.cuda.is_available())"
```

3. Compress audio before uploading:
```bash
# Reduce quality
ffmpeg -i input.wav -ar 16000 -ac 1 output.wav
```

**Problem: High memory usage**

Solutions:
```bash
# Use smaller model
WHISPER_MODEL_SIZE=tiny

# Limit concurrent transcriptions
MAX_CONCURRENT_TRANSCRIPTIONS=1

# For Docker, limit container memory
docker run --memory="2g" talk-to-doc:latest
```

**Problem: Frontend slow to load**

Solution:
```bash
# Enable production build optimizations
cd web/frontend
npm run build

# Verify gzip compression is enabled
# Check Network tab in browser DevTools
```

## Performance Tuning

### Whisper Model Selection

Choose based on your requirements:

| Model  | Speed    | Accuracy | RAM    | Use Case                    |
|--------|----------|----------|--------|-----------------------------|
| tiny   | Fastest  | Low      | ~1GB   | Quick testing, demo         |
| base   | Fast     | Good     | ~1GB   | **Recommended for most**    |
| small  | Medium   | Better   | ~2GB   | Higher accuracy needed      |
| medium | Slow     | High     | ~5GB   | Professional use            |
| large  | Slowest  | Highest  | ~10GB  | Maximum accuracy required   |

### GPU Acceleration

For 5-10x faster transcription:

**Requirements:**
- NVIDIA GPU with CUDA support
- CUDA Toolkit installed
- 4GB+ VRAM

**Setup:**
```bash
# Install CUDA-enabled PyTorch
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Configure
# In .env:
WHISPER_DEVICE=cuda
ENABLE_GPU=true

# Verify
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
```

### Optimization Tips

**1. Model caching:** Models are cached after first download in `~/.cache/whisper/`

**2. Audio preprocessing:**
```bash
# Optimal audio format for Whisper
ffmpeg -i input.* -ar 16000 -ac 1 -acodec pcm_s16le output.wav
```

**3. Concurrent processing:**
```bash
# In .env
MAX_CONCURRENT_TRANSCRIPTIONS=2  # Adjust based on CPU/GPU
```

**4. Logging level:**
```bash
# In production
LOG_LEVEL=WARNING  # Reduce log overhead
```

## Getting Help

If you encounter issues not covered here:

1. **Check logs:**
   ```bash
   bash docker-logs.sh
   bash docker-logs-web.sh
   ```

2. **Run verification:**
   ```bash
   python verify_installation.py
   ```

3. **Check system resources:**
   ```bash
   docker stats  # Monitor Docker resource usage
   ```

4. **Search existing issues:** Check GitHub issues for similar problems

5. **Create new issue:** Include:
   - Error message (full traceback)
   - Docker/Python version
   - Operating system
   - Steps to reproduce
   - Relevant logs
