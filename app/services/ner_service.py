"""NER analysis service."""

import logging
from typing import Any

from .model_manager import model_manager

logger = logging.getLogger(__name__)


async def analyze_medical_text(
    text: str,
    model_key: str,
    confidence_threshold: float = 0.65
) -> dict[str, Any]:
    """
    Analyze medical text using specified model.

    Args:
        text: Text to analyze
        model_key: Model identifier (disease, anatomy, etc.)
        confidence_threshold: Minimum confidence score

    Returns:
        Dictionary with entities and analysis results
    """
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    if len(text) > 100000:  # 100K character limit
        raise ValueError("Text is too long. Maximum 100,000 characters allowed.")

    logger.info(
        f"Analyzing text (length: {len(text)}) with model '{model_key}' "
        f"(threshold: {confidence_threshold})"
    )

    # Run inference using model manager
    result = model_manager.run_inference(
        model_key=model_key,
        text=text,
        confidence_threshold=confidence_threshold
    )

    logger.info(
        f"Analysis complete: {result['statistics']['total_entities']} entities found "
        f"in {result['processing_time_ms']:.2f}ms"
    )

    return result
