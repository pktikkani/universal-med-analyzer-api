"""Universal Medical Text Analyzer API - FastAPI Application."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .services import model_manager
from .api.routes import analysis, models, export

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle manager for FastAPI app.

    On startup: Pre-load all 6 core medical NER models for instant access.
    """
    logger.info("🚀 Starting Universal Medical Text Analyzer API...")
    logger.info(f"Environment: {settings.environment}")
    logger.info(f"Device: {settings.device.upper()}")

    # Pre-load core models on startup
    try:
        model_manager.preload_core_models()
    except Exception as e:
        logger.error(f"Failed to pre-load models: {e}")
        logger.warning("API will start but model loading failed!")

    yield

    # Cleanup on shutdown
    logger.info("🛑 Shutting down API...")
    try:
        model_manager.cleanup()
        logger.info("✓ Models unloaded successfully")
    except Exception as e:
        logger.error(f"Error during cleanup: {e}")

    logger.info("👋 Goodbye!")


# Create FastAPI app
app = FastAPI(
    title="Universal Medical Text Analyzer API",
    description="Medical NER API with intelligent model management for M4 Max",
    version="0.1.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Root endpoint
@app.get("/")
async def root():
    """API root endpoint."""
    return JSONResponse(content={
        "name": "Universal Medical Text Analyzer API",
        "version": "0.1.0",
        "status": "online",
        "device": settings.device,
        "loaded_models": len(model_manager.get_loaded_models()),
        "docs": "/docs",
    })


# Health check
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        memory_stats = model_manager.get_system_memory_stats()
        return JSONResponse(content={
            "status": "healthy",
            "device": settings.device,
            "loaded_models": len(model_manager.get_loaded_models()),
            "memory_usage_mb": memory_stats["model_memory_mb"],
            "ram_available_gb": memory_stats["available_ram_gb"],
        })
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "error": str(e)}
        )


# Include routers
app.include_router(analysis.router)
app.include_router(models.router)
app.include_router(export.router)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Handle unexpected exceptions."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "detail": "An unexpected error occurred. Please try again later.",
            "error_type": type(exc).__name__
        }
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "development"
    )
