"""FastAPI application for Talk to Doc web interface.

This module sets up the FastAPI application with all routes, middleware,
and configuration for serving both the API and static frontend files.
"""

import structlog
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .config import api_settings
from .dependencies import initialize_logging
from .models import ErrorResponse
from .routes import health, reports, transcription, upload, veterinary_terms

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan manager.

    Handles startup and shutdown events for proper resource management.

    Args:
        app: FastAPI application instance

    Yields:
        None
    """
    # Startup
    logger.info("Starting Talk to Doc API")

    # Initialize logging
    initialize_logging()

    # Ensure directories exist
    api_settings.upload_dir.mkdir(parents=True, exist_ok=True)

    logger.info(
        "API started successfully",
        version=api_settings.api_version,
        upload_dir=str(api_settings.upload_dir),
    )

    yield

    # Shutdown
    logger.info("Shutting down Talk to Doc API")


# Create FastAPI application
app = FastAPI(
    title=api_settings.api_title,
    version=api_settings.api_version,
    description="""
    Talk to Doc API provides medical audio transcription and report generation capabilities.

    ## Features

    * **Upload Audio**: Upload audio files for transcription
    * **Transcription**: Transcribe audio using Whisper AI
    * **Report Generation**: Generate structured medical reports
    * **Export**: Download reports as DOCX documents

    ## Workflow

    1. Upload an audio file → Get file_id
    2. Transcribe the audio → Get transcription_id and text
    3. Generate report with patient info → Get report_id
    4. Download report as DOCX
    """,
    docs_url="/docs" if api_settings.enable_docs else None,
    redoc_url="/redoc" if api_settings.enable_docs else None,
    lifespan=lifespan,
    root_path=api_settings.root_path,  # For reverse proxy support (e.g., Nginx)
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=api_settings.cors_origins_list,
    allow_credentials=False,  # Must be False when using wildcard origins
    allow_methods=["*"],  # Allow all methods
    allow_headers=["*"],  # Allow all headers
    expose_headers=["*"],  # Expose all response headers
    max_age=600,  # Cache preflight requests for 10 minutes
)


# Exception handlers


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
    """Handle validation errors with detailed error information.

    Args:
        request: Request that caused the exception
        exc: Validation exception raised

    Returns:
        JSON error response with validation details
    """
    errors = exc.errors()
    logger.error(
        "Validation error",
        errors=errors,
        body=exc.body,
        path=request.url.path,
    )

    error_response = ErrorResponse(
        error="ValidationError",
        message="Invalid request data",
        details={"validation_errors": errors},
    )

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=error_response.model_dump(mode='json'),
    )


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle HTTP exceptions with structured error response.

    Args:
        request: Request that caused the exception
        exc: HTTP exception raised

    Returns:
        JSON error response
    """
    logger.warning(
        "HTTP exception",
        status_code=exc.status_code,
        detail=exc.detail,
        path=request.url.path,
    )

    error_response = ErrorResponse(
        error="HTTPException",
        message=exc.detail,
        details={"status_code": exc.status_code},
    )

    return JSONResponse(
        status_code=exc.status_code,
        content=error_response.model_dump(),
    )


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions.

    Args:
        request: Request that caused the exception
        exc: Exception raised

    Returns:
        JSON error response
    """
    logger.error(
        "Unexpected exception",
        error=str(exc),
        error_type=type(exc).__name__,
        path=request.url.path,
    )

    error_response = ErrorResponse(
        error="InternalServerError",
        message="An unexpected error occurred",
        details={"error_type": type(exc).__name__, "error_message": str(exc)},
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response.model_dump(mode='json'),
    )


# Include routers
app.include_router(health.router, prefix=api_settings.api_prefix)
app.include_router(upload.router, prefix=api_settings.api_prefix)
app.include_router(transcription.router, prefix=api_settings.api_prefix)
app.include_router(reports.router, prefix=api_settings.api_prefix)
app.include_router(veterinary_terms.router, prefix=api_settings.api_prefix)


# Serve static files and SPA
if api_settings.frontend_dir.exists():
    # Mount static assets (JS, CSS, images)
    assets_dir = api_settings.frontend_dir / "assets"
    if assets_dir.exists():
        app.mount(
            "/assets",
            StaticFiles(directory=str(assets_dir)),
            name="assets",
        )
        
        # Also serve assets with root_path prefix for nginx compatibility
        if api_settings.root_path:
            clean_root_path = api_settings.root_path.strip("/")
            if clean_root_path:
                app.mount(
                    f"/{clean_root_path}/assets",
                    StaticFiles(directory=str(assets_dir)),
                    name="prefixed_assets",
                )

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str) -> FileResponse:
        """Serve the React SPA for all non-API routes.

        This enables client-side routing by serving index.html
        for all routes not handled by the API.

        Args:
            full_path: Requested path

        Returns:
            index.html or requested static file
        """
        # Check if it's a request for a static file
        file_path = api_settings.frontend_dir / full_path

        if file_path.is_file():
            return FileResponse(file_path)

        # For all other routes, serve index.html (SPA)
        index_path = api_settings.frontend_dir / "index.html"
        if index_path.exists():
            return FileResponse(index_path)

        # Fallback if index.html not found
        return HTMLResponse(
            content="""
            <html>
                <head><title>Talk to Doc</title></head>
                <body>
                    <h1>Talk to Doc API</h1>
                    <p>Frontend not built. Please build the frontend first.</p>
                    <p><a href="/docs">View API Documentation</a></p>
                </body>
            </html>
            """,
            status_code=200,
        )
else:
    logger.warning(
        "Frontend directory not found, serving API only",
        frontend_dir=str(api_settings.frontend_dir),
    )

    @app.get("/")
    async def root_fallback() -> HTMLResponse:
        """Fallback root endpoint when frontend is not available."""
        return HTMLResponse(
            content=f"""
            <html>
                <head><title>Talk to Doc API</title></head>
                <body style="font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px;">
                    <h1>Talk to Doc API</h1>
                    <p>Version: {api_settings.api_version}</p>
                    <p>The frontend is not built yet. The API is available at:</p>
                    <ul>
                        <li><a href="{api_settings.api_prefix}/health">Health Check</a></li>
                        <li><a href="/docs">API Documentation (Swagger)</a></li>
                        <li><a href="/redoc">API Documentation (ReDoc)</a></li>
                    </ul>
                    <h2>Quick Start</h2>
                    <ol>
                        <li>Upload an audio file: POST {api_settings.api_prefix}/upload</li>
                        <li>Transcribe: POST {api_settings.api_prefix}/transcribe/{{file_id}}</li>
                        <li>Generate report: POST {api_settings.api_prefix}/reports</li>
                        <li>Download DOCX: GET {api_settings.api_prefix}/reports/{{report_id}}/download</li>
                    </ol>
                </body>
            </html>
            """,
            status_code=200,
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host=api_settings.api_host,
        port=api_settings.api_port,
        reload=True,
        log_level="info",
    )
