"""Analysis endpoints for medical text NER."""

import logging
import uuid
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from fastapi.responses import JSONResponse

from ...models.schemas import (
    AnalysisRequest,
    AnalysisResponse,
    Entity,
    UploadResponse,
)
from ...models.database import db
from ...services import analyze_medical_text, extract_text_from_file

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["analysis"])


@router.post("/upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    use_ocr: bool = Form(default=False)
):
    """
    Upload a file and extract text.

    Supports: PDF, DOCX, TXT
    Optional: Mistral OCR for scanned/complex documents
    """
    try:
        # Validate file size (10MB limit)
        content = await file.read()
        if len(content) > 10 * 1024 * 1024:  # 10MB
            raise HTTPException(
                status_code=413,
                detail="File too large. Maximum size is 10MB."
            )

        # Extract text
        from io import BytesIO
        file_obj = BytesIO(content)

        text, extraction_method = await extract_text_from_file(
            file_obj,
            file.filename or "document.txt",
            use_ocr=use_ocr
        )

        if not text.strip():
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from the file"
            )

        return UploadResponse(
            filename=file.filename or "document.txt",
            text=text,
            text_length=len(text),
            extraction_method=extraction_method,
            extracted_at=datetime.now()
        )

    except ValueError as e:
        logger.error(f"Upload validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Upload failed: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/analyze", response_model=AnalysisResponse)
async def analyze_text(request: AnalysisRequest):
    """
    Analyze medical text with specified model.

    Returns: Entity detection results with confidence scores
    """
    try:
        start_time = datetime.now()

        # Run NER analysis
        result = await analyze_medical_text(
            text=request.text,
            model_key=request.model_key,
            confidence_threshold=request.confidence_threshold
        )

        # Generate unique analysis ID
        analysis_id = str(uuid.uuid4())

        # Convert entities to Pydantic models
        entities = [Entity(**entity) for entity in result["entities"]]

        # Create response
        response = AnalysisResponse(
            id=analysis_id,
            filename=None,
            model_used=result["model_used"],
            model_key=result["model_key"],
            confidence_threshold=request.confidence_threshold,
            entities=entities,
            statistics=result["statistics"],
            text_length=len(request.text),
            analyzed_at=datetime.now(),
            processing_time_ms=result["processing_time_ms"]
        )

        # Save to database
        try:
            db.save_analysis(
                analysis_id=analysis_id,
                user_id=request.user_id,
                filename=None,
                model_used=result["model_used"],
                model_key=result["model_key"],
                confidence_threshold=request.confidence_threshold,
                text_content=request.text,
                entities=[e.model_dump() for e in entities],
                statistics=result["statistics"],
                text_length=len(request.text),
                processing_time_ms=result["processing_time_ms"]
            )
            logger.info(f"Saved analysis {analysis_id} to database")
        except Exception as e:
            logger.warning(f"Failed to save analysis to database: {e}")
            # Don't fail the request if DB save fails

        return response

    except ValueError as e:
        logger.error(f"Analysis validation error: {e}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.get("/analyses/{analysis_id}", response_model=AnalysisResponse)
async def get_analysis(analysis_id: str):
    """Retrieve a previously saved analysis."""
    try:
        analysis = db.get_analysis(analysis_id)

        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")

        # Convert to response format
        entities = [Entity(**entity) for entity in analysis["entities"]]

        return AnalysisResponse(
            id=analysis["id"],
            filename=analysis["filename"],
            model_used=analysis["model_used"],
            model_key=analysis["model_key"],
            confidence_threshold=analysis["confidence_threshold"],
            entities=entities,
            statistics=analysis["statistics"],
            text_length=analysis["text_length"],
            analyzed_at=datetime.fromtimestamp(analysis["created_at"]),
            processing_time_ms=analysis["processing_time_ms"]
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to retrieve analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to retrieve analysis: {str(e)}"
        )


@router.get("/analyses")
async def list_analyses(user_id: str, limit: int = 50, offset: int = 0):
    """List all analyses for a user."""
    try:
        analyses = db.get_user_analyses(user_id, limit=limit, offset=offset)
        return JSONResponse(content={"analyses": analyses, "total": len(analyses)})
    except Exception as e:
        logger.error(f"Failed to list analyses: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list analyses: {str(e)}"
        )


@router.delete("/analyses/{analysis_id}")
async def delete_analysis(analysis_id: str):
    """Delete an analysis."""
    try:
        success = db.delete_analysis(analysis_id)

        if not success:
            raise HTTPException(status_code=404, detail="Analysis not found")

        return JSONResponse(content={"status": "deleted", "id": analysis_id})

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to delete analysis: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to delete analysis: {str(e)}"
        )
