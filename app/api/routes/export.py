"""Export endpoints for analysis results."""

import logging
import csv
import io
import json
from datetime import datetime
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse, Response

from ...models.database import db

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/export", tags=["export"])


@router.get("/{analysis_id}/json")
async def export_json(analysis_id: str):
    """Export analysis results as JSON."""
    try:
        analysis = db.get_analysis(analysis_id)

        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")

        # Format the export
        export_data = {
            "document_id": analysis["id"],
            "filename": analysis["filename"],
            "analyzed_at": datetime.fromtimestamp(analysis["created_at"]).isoformat(),
            "model_used": analysis["model_used"],
            "model_key": analysis["model_key"],
            "confidence_threshold": analysis["confidence_threshold"],
            "text_length": analysis["text_length"],
            "processing_time_ms": analysis["processing_time_ms"],
            "entities": analysis["entities"],
            "statistics": analysis["statistics"],
            "text_content": analysis["text_content"],
        }

        json_str = json.dumps(export_data, indent=2)

        return Response(
            content=json_str,
            media_type="application/json",
            headers={
                "Content-Disposition": f"attachment; filename=analysis_{analysis_id[:8]}.json"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"JSON export failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Export failed: {str(e)}"
        )


@router.get("/{analysis_id}/csv")
async def export_csv(analysis_id: str):
    """Export analysis results as CSV."""
    try:
        analysis = db.get_analysis(analysis_id)

        if not analysis:
            raise HTTPException(status_code=404, detail="Analysis not found")

        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output)

        # Write header
        writer.writerow([
            "ID",
            "Entity Type",
            "Text",
            "Confidence",
            "Start Position",
            "End Position"
        ])

        # Write entity rows
        for entity in analysis["entities"]:
            writer.writerow([
                entity["id"],
                entity["label"],
                entity["text"],
                f"{entity['confidence']:.4f}",
                entity["start"],
                entity["end"],
            ])

        csv_content = output.getvalue()
        output.close()

        return Response(
            content=csv_content,
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=analysis_{analysis_id[:8]}.csv"
            }
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"CSV export failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Export failed: {str(e)}"
        )


@router.get("/{analysis_id}/pdf")
async def export_pdf(analysis_id: str):
    """
    Export analysis results as PDF.

    Note: This is a placeholder. Full PDF generation with charts and formatting
    would typically be done client-side or with a library like ReportLab.
    """
    raise HTTPException(
        status_code=501,
        detail="PDF export is best implemented client-side using jsPDF. "
               "Use JSON export and generate PDF in frontend for better styling."
    )
