"""Health check endpoints."""

from datetime import datetime

import structlog
from fastapi import APIRouter

from ..config import api_settings
from ..models import HealthResponse, HealthStatus

router = APIRouter(tags=["health"])
logger = structlog.get_logger()


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Check API health status.

    Returns:
        Health status information including service availability
    """
    logger.debug("Health check requested")

    # Check various services
    services = {
        "api": True,
        "whisper": True,  # Would check if model is loaded
        "repository": True,  # Would check if storage is accessible
    }

    # Determine overall status
    if all(services.values()):
        status = HealthStatus.HEALTHY
    elif any(services.values()):
        status = HealthStatus.DEGRADED
    else:
        status = HealthStatus.UNHEALTHY

    return HealthResponse(
        status=status,
        timestamp=datetime.utcnow(),
        version=api_settings.api_version,
        services=services,
    )


@router.get("/")
async def root() -> dict:
    """Root endpoint with API information.

    Returns:
        Basic API information
    """
    return {
        "name": api_settings.api_title,
        "version": api_settings.api_version,
        "status": "online",
        "docs": "/docs" if api_settings.enable_docs else None,
    }
