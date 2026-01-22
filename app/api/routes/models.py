"""Model management endpoints."""

import logging
from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse

from ...models.schemas import ModelInfo, ModelStatus, MemoryStats
from ...services import model_manager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/models", tags=["models"])


@router.get("/", response_model=list[ModelInfo])
async def list_models():
    """List all available medical NER models."""
    try:
        models = model_manager.get_all_models_info()
        return [ModelInfo(**model) for model in models]
    except Exception as e:
        logger.error(f"Failed to list models: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list models: {str(e)}"
        )


@router.get("/{model_key}", response_model=ModelInfo)
async def get_model_info(model_key: str):
    """Get information about a specific model."""
    try:
        model_info = model_manager.get_model_info(model_key)
        return ModelInfo(**model_info)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to get model info: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get model info: {str(e)}"
        )


@router.get("/status/all", response_model=ModelStatus)
async def get_models_status():
    """Get current status of all models (loaded/available)."""
    try:
        status = model_manager.get_status()
        return ModelStatus(**status)
    except Exception as e:
        logger.error(f"Failed to get models status: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get models status: {str(e)}"
        )


@router.post("/load/{model_key}")
async def load_model(model_key: str):
    """Load an optional model into memory."""
    try:
        result = model_manager.load_model(model_key)
        return JSONResponse(content=result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to load model: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to load model: {str(e)}"
        )


@router.post("/unload/{model_key}")
async def unload_model(model_key: str):
    """Unload an optional model from memory."""
    try:
        result = model_manager.unload_model(model_key)
        return JSONResponse(content=result)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Failed to unload model: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to unload model: {str(e)}"
        )


@router.get("/memory/stats", response_model=MemoryStats)
async def get_memory_stats():
    """Get detailed system memory statistics."""
    try:
        stats = model_manager.get_system_memory_stats()
        return MemoryStats(**stats)
    except Exception as e:
        logger.error(f"Failed to get memory stats: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get memory stats: {str(e)}"
        )
