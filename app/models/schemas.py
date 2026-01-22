"""Pydantic schemas for request/response models."""

from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field


class Entity(BaseModel):
    """Detected medical entity."""

    id: int
    label: str = Field(description="Entity type (e.g., Disease, Anatomy)")
    text: str = Field(description="Extracted text")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score")
    start: int = Field(description="Start position in text")
    end: int = Field(description="End position in text")


class AnalysisRequest(BaseModel):
    """Request for text analysis."""

    text: str = Field(min_length=1, description="Text to analyze")
    model_key: str = Field(description="Model identifier (anatomy, disease, etc.)")
    confidence_threshold: float = Field(
        default=0.65,
        ge=0.0,
        le=1.0,
        description="Minimum confidence threshold"
    )
    user_id: str | None = Field(default=None, description="User identifier")


class AnalysisResponse(BaseModel):
    """Response with analysis results."""

    id: str = Field(description="Analysis ID")
    filename: str | None = Field(default=None, description="Original filename")
    model_used: str = Field(description="Display name of model used")
    model_key: str = Field(description="Internal model key")
    confidence_threshold: float
    entities: list[Entity]
    statistics: dict = Field(description="Entity statistics")
    text_length: int
    analyzed_at: datetime
    processing_time_ms: float


class ModelInfo(BaseModel):
    """Information about a medical NER model."""

    key: str = Field(description="Internal model key")
    display_name: str = Field(description="User-friendly name")
    category: str = Field(description="Model category")
    description: str = Field(description="Model description")
    is_core: bool = Field(description="Whether model is pre-loaded")
    is_loaded: bool = Field(default=False, description="Current load status")


class ModelStatus(BaseModel):
    """Current status of loaded models."""

    loaded_models: list[str]
    available_models: list[ModelInfo]
    memory_usage_mb: float
    device: str


class MemoryStats(BaseModel):
    """System memory statistics."""

    total_ram_gb: float
    used_ram_gb: float
    available_ram_gb: float
    ram_percent: float
    model_memory_mb: float
    device: str


class ExportRequest(BaseModel):
    """Request to export analysis results."""

    format: Literal["json", "csv", "pdf"] = Field(description="Export format")


class UploadResponse(BaseModel):
    """Response after file upload and text extraction."""

    filename: str
    text: str
    text_length: int
    extraction_method: Literal["client", "pypdf", "docx", "mistral_ocr", "txt"]
    extracted_at: datetime


# Mistral OCR API Response Schemas
class MistralOCRMessage(BaseModel):
    """Mistral OCR message content."""
    role: str
    content: str


class MistralOCRChoice(BaseModel):
    """Mistral OCR API choice."""
    index: int
    message: MistralOCRMessage
    finish_reason: str | None = None


class MistralOCRResponse(BaseModel):
    """
    Mistral OCR API response schema.

    When using document_annotation, the response includes:
    - Extracted text in message.content
    - Document structure preserved
    - Table reconstruction (if present)
    - Formatting maintained

    Example response:
    {
        "id": "xxx",
        "object": "chat.completion",
        "created": 1234567890,
        "model": "mistral-ocr-2512",
        "choices": [{
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "Extracted text here..."
            },
            "finish_reason": "stop"
        }],
        "usage": {...}
    }
    """
    id: str
    object: str
    created: int
    model: str
    choices: list[MistralOCRChoice]
    usage: dict | None = None
