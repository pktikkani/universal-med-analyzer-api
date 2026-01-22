"""Text extraction service for various file formats."""

import logging
import httpx
from pathlib import Path
from typing import BinaryIO, Literal
from pypdf import PdfReader
from docx import Document

from ..config import settings

logger = logging.getLogger(__name__)


async def extract_text_from_file(
    file: BinaryIO,
    filename: str,
    use_ocr: bool = False
) -> tuple[str, Literal["pypdf", "docx", "txt", "mistral_ocr"]]:
    """
    Extract text from uploaded file.

    Args:
        file: File object
        filename: Original filename
        use_ocr: Whether to use Mistral OCR for complex/scanned documents

    Returns:
        Tuple of (extracted_text, extraction_method)
    """
    file_ext = Path(filename).suffix.lower()

    logger.info(f"Extracting text from {filename} (type: {file_ext})")

    try:
        if file_ext == ".pdf":
            return await _extract_from_pdf(file, use_ocr)
        elif file_ext in [".docx", ".doc"]:
            return await _extract_from_docx(file)
        elif file_ext == ".txt":
            return _extract_from_txt(file)
        else:
            raise ValueError(
                f"Unsupported file type: {file_ext}. "
                "Supported formats: PDF, DOCX, TXT"
            )
    except Exception as e:
        logger.error(f"Text extraction failed: {e}")
        raise


async def _extract_from_pdf(
    file: BinaryIO,
    use_ocr: bool = False
) -> tuple[str, Literal["pypdf", "mistral_ocr"]]:
    """Extract text from PDF file."""
    try:
        # Try pypdf first (fast, works for text-based PDFs)
        pdf_reader = PdfReader(file)
        text_parts = []

        for page_num, page in enumerate(pdf_reader.pages, 1):
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)

        extracted_text = "\n\n".join(text_parts)

        # Check if extraction was successful (has meaningful content)
        if len(extracted_text.strip()) > 50:
            logger.info(
                f"Extracted {len(extracted_text)} characters from "
                f"{len(pdf_reader.pages)} pages using pypdf"
            )
            return extracted_text, "pypdf"

        # If pypdf extraction failed and OCR is enabled, use Mistral OCR
        if use_ocr and settings.mistral_api_key:
            logger.info("pypdf extraction insufficient, trying Mistral OCR...")
            file.seek(0)  # Reset file pointer
            return await _extract_with_mistral_ocr(file)

        # If no OCR, return whatever we got
        logger.warning(
            "pypdf extraction yielded minimal text. "
            "Consider enabling Mistral OCR for scanned documents."
        )
        return extracted_text, "pypdf"

    except Exception as e:
        logger.error(f"PDF extraction failed: {e}")
        raise ValueError(f"Failed to extract text from PDF: {str(e)}")


async def _extract_with_mistral_ocr(file: BinaryIO) -> tuple[str, Literal["mistral_ocr"]]:
    """
    Extract text from scanned/complex PDF using Mistral OCR API.

    Uses document_annotation format which provides:
    - Full text extraction with preserved formatting
    - Table reconstruction with proper structure
    - Handwriting recognition support
    - Multi-column layout handling
    - Medical terminology optimized

    The document_annotation format returns the extracted text directly
    in the response content, with structure preserved.

    Cost: $1-2 per 1000 pages (use Batch API for 50% discount)
    """
    if not settings.mistral_api_key:
        raise ValueError("Mistral API key not configured")

    try:
        logger.info("Starting Mistral OCR with document_annotation...")

        # Read file content and encode as base64
        import base64
        file_content = file.read()
        base64_content = base64.b64encode(file_content).decode('utf-8')

        # Call Mistral OCR API
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.mistral.ai/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.mistral_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "mistral-ocr-2512",
                    "messages": [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "image_url",
                                    "image_url": f"data:application/pdf;base64,{base64_content}"
                                },
                                {
                                    "type": "text",
                                    "text": "Extract all text from this medical document. Preserve formatting, structure, and any tables."
                                }
                            ]
                        }
                    ],
                    # document_annotation: Returns structured text with preserved formatting
                    # Alternative: bbox_annotation (returns bounding boxes for each element)
                    "annotations": ["document_annotation"]
                }
            )
            response.raise_for_status()

        # Parse response with schema validation
        from ..models.schemas import MistralOCRResponse
        result_data = response.json()

        # Validate response structure
        try:
            validated_response = MistralOCRResponse(**result_data)
            extracted_text = validated_response.choices[0].message.content
        except Exception as validation_error:
            logger.warning(f"Schema validation failed, using raw response: {validation_error}")
            # Fallback to raw parsing if validation fails
            extracted_text = result_data["choices"][0]["message"]["content"]

        logger.info(
            f"Mistral OCR extracted {len(extracted_text)} characters "
            f"using document_annotation format "
            "(Cost: $1-2/1000 pages)"
        )

        return extracted_text, "mistral_ocr"

    except httpx.HTTPError as e:
        logger.error(f"Mistral OCR API error: {e}")
        raise ValueError(f"Mistral OCR failed: {str(e)}")
    except Exception as e:
        logger.error(f"Mistral OCR unexpected error: {e}")
        raise ValueError(f"OCR processing failed: {str(e)}")


async def _extract_from_docx(file: BinaryIO) -> tuple[str, Literal["docx"]]:
    """Extract text from DOCX file."""
    try:
        doc = Document(file)
        text_parts = []

        # Extract paragraphs
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text)

        # Extract tables
        for table in doc.tables:
            for row in table.rows:
                row_text = "\t".join(cell.text for cell in row.cells)
                if row_text.strip():
                    text_parts.append(row_text)

        extracted_text = "\n\n".join(text_parts)

        logger.info(
            f"Extracted {len(extracted_text)} characters from DOCX "
            f"({len(doc.paragraphs)} paragraphs, {len(doc.tables)} tables)"
        )

        return extracted_text, "docx"

    except Exception as e:
        logger.error(f"DOCX extraction failed: {e}")
        raise ValueError(f"Failed to extract text from DOCX: {str(e)}")


def _extract_from_txt(file: BinaryIO) -> tuple[str, Literal["txt"]]:
    """Extract text from TXT file."""
    try:
        content = file.read()

        # Try UTF-8 first, fall back to latin-1
        try:
            text = content.decode("utf-8")
        except UnicodeDecodeError:
            text = content.decode("latin-1")

        logger.info(f"Extracted {len(text)} characters from TXT file")

        return text, "txt"

    except Exception as e:
        logger.error(f"TXT extraction failed: {e}")
        raise ValueError(f"Failed to extract text from TXT: {str(e)}")
