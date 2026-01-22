# Mistral OCR Document Annotation Schema Guide

## Overview

The `document_annotation` format is Mistral OCR's high-level annotation mode that extracts and structures text from documents while preserving formatting, layout, and semantic structure.

## What is Document Annotation?

**Document Annotation** is one of two annotation modes provided by Mistral OCR:

1. **`document_annotation`** ✅ (What we use)
   - Returns cleaned, structured text
   - Preserves document formatting
   - Reconstructs tables as Markdown/HTML
   - Maintains paragraph structure
   - Best for: Medical reports, forms, documents with complex layouts

2. **`bbox_annotation`** (Alternative)
   - Returns bounding box coordinates for each text element
   - Provides pixel-level positioning
   - Best for: Custom layout analysis, form field extraction

## Implementation Location

**Backend Only**: `/Users/pavan/Documents/PycharmProjects/universal-med-analyzer-api/app/services/text_extraction.py`

**Line 135**:
```python
"annotations": ["document_annotation"]
```

## Request Schema

### API Endpoint
```
POST https://api.mistral.ai/v1/chat/completions
```

### Request Structure

```python
{
    "model": "mistral-ocr-2512",
    "messages": [
        {
            "role": "user",
            "content": [
                {
                    "type": "image_url",
                    "image_url": "data:application/pdf;base64,{BASE64_ENCODED_PDF}"
                },
                {
                    "type": "text",
                    "text": "Extract all text from this medical document. Preserve formatting, structure, and any tables."
                }
            ]
        }
    ],
    "annotations": ["document_annotation"]  # ← KEY: Enables document annotation
}
```

### Key Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `model` | `"mistral-ocr-2512"` | Latest Mistral OCR model |
| `annotations` | `["document_annotation"]` | Enable structured text extraction |
| `image_url` | `data:application/pdf;base64,...` | Base64-encoded PDF content |
| `text` prompt | Custom extraction instructions | Guide the extraction behavior |

## Response Schema

### Pydantic Models (Backend)

**File**: `app/models/schemas.py` (Lines 96-139)

```python
class MistralOCRMessage(BaseModel):
    """Message content from Mistral OCR."""
    role: str              # "assistant"
    content: str           # Extracted text (main output)

class MistralOCRChoice(BaseModel):
    """API choice structure."""
    index: int             # Choice index (usually 0)
    message: MistralOCRMessage
    finish_reason: str | None  # "stop" when complete

class MistralOCRResponse(BaseModel):
    """Complete API response."""
    id: str                # Request ID
    object: str            # "chat.completion"
    created: int           # Unix timestamp
    model: str             # "mistral-ocr-2512"
    choices: list[MistralOCRChoice]
    usage: dict | None     # Token usage stats
```

### Example Response

```json
{
    "id": "cmpl-abc123",
    "object": "chat.completion",
    "created": 1706025600,
    "model": "mistral-ocr-2512",
    "choices": [
        {
            "index": 0,
            "message": {
                "role": "assistant",
                "content": "MEDICAL REPORT\n\nPatient: John Doe\nDate: 2026-01-22\n\nDIAGNOSIS:\n- Hypertension (Stage 2)\n- Type 2 Diabetes Mellitus\n\nMEDICATIONS:\n| Medication | Dose | Frequency |\n|------------|------|----------|\n| Metformin | 1000mg | BID |\n| Lisinopril | 20mg | Daily |\n\nVITAL SIGNS:\nBP: 145/92 mmHg\nHbA1c: 7.8%"
            },
            "finish_reason": "stop"
        }
    ],
    "usage": {
        "prompt_tokens": 125,
        "completion_tokens": 89,
        "total_tokens": 214
    }
}
```

## What Document Annotation Extracts

### 1. **Plain Text**
```
Original PDF: "Patient presents with chest pain."
Extracted:     "Patient presents with chest pain."
```

### 2. **Formatted Text**
```
Original PDF:
    DIAGNOSIS
    ─────────
    Acute Myocardial Infarction

Extracted:
    DIAGNOSIS
    Acute Myocardial Infarction
```

### 3. **Tables** (Converted to Markdown)
```
Original PDF:
┌──────────┬──────┬───────────┐
│ Drug     │ Dose │ Frequency │
├──────────┼──────┼───────────┤
│ Aspirin  │ 81mg │ Daily     │
│ Atorva.. │ 40mg │ HS        │
└──────────┴──────┴───────────┘

Extracted:
| Drug | Dose | Frequency |
|------|------|-----------|
| Aspirin | 81mg | Daily |
| Atorvastatin | 40mg | HS |
```

### 4. **Multi-Column Layouts**
- Preserves reading order
- Maintains column separation
- Handles complex layouts (e.g., medical forms)

### 5. **Handwritten Text**
- Basic handwriting recognition
- Best for printed + handwritten combo
- Quality varies by handwriting clarity

## Frontend UI Implementation

### Location
**File**: `/Users/pavan/WebstormProjects/universal-med-analyzer-ui/components/upload/FileUpload.tsx`

### UI Control

```tsx
// State for enhanced extraction toggle
const [useAdvancedExtraction, setUseAdvancedExtraction] = useState(false);

// Checkbox in UI
<input
  type="checkbox"
  id="advanced-extraction"
  checked={useAdvancedExtraction}
  onChange={(e) => setUseAdvancedExtraction(e.target.checked)}
/>
<label htmlFor="advanced-extraction">
  Enhanced Extraction for Scanned Documents
</label>
<p>
  Use AI-powered extraction for scanned PDFs, images, or handwritten notes.
  Recommended for complex documents with tables or poor quality scans.
</p>

// Pass to API
const response = await uploadFile(file, useAdvancedExtraction);
```

### User Experience

**When Unchecked (Default)**:
- Uses `pypdf` (fast, free)
- Good for text-based PDFs
- Fallback to Mistral OCR if extraction fails

**When Checked**:
- Forces Mistral OCR `document_annotation`
- Best for scanned/image PDFs
- Handles tables, handwriting, complex layouts
- Costs $1-2 per 1000 pages
- Takes 2-5 seconds per page

## Processing Flow

```
User uploads PDF + checks "Enhanced Extraction"
          ↓
Frontend sends: { file, use_ocr: true }
          ↓
Backend receives upload request
          ↓
Skips pypdf, goes directly to Mistral OCR
          ↓
Converts PDF to base64
          ↓
POST to Mistral API with document_annotation
          ↓
Mistral processes:
  - OCR scanned text
  - Detect tables
  - Reconstruct layout
  - Format as structured text
          ↓
Returns: MistralOCRResponse
          ↓
Backend validates with Pydantic schema
          ↓
Extracts: response.choices[0].message.content
          ↓
Returns to frontend: { text, method: "mistral_ocr" }
          ↓
User sees extracted text in analyzer
```

## Cost & Performance

### Pricing
- **Standard**: $2 per 1,000 pages
- **Batch API**: $1 per 1,000 pages (50% discount)

### Performance
| Document Type | Pages | Time | Cost |
|--------------|-------|------|------|
| Simple scan | 1 | 2-3s | $0.002 |
| Complex medical report | 5 | 8-12s | $0.01 |
| Full medical record | 100 | 3-5 min | $0.20 |

### When to Use
✅ **Use Document Annotation for**:
- Scanned PDFs (no text layer)
- Image-based documents
- Documents with tables
- Handwritten notes
- Poor quality scans
- Complex multi-column layouts

❌ **Don't use for**:
- Text-based PDFs (use pypdf instead - free & fast)
- Simple plain text documents
- High-volume batch processing (cost adds up)

## Validation & Error Handling

### Schema Validation

```python
# Backend validates response structure
try:
    validated_response = MistralOCRResponse(**result_data)
    extracted_text = validated_response.choices[0].message.content
except Exception as validation_error:
    # Fallback to raw parsing if schema changes
    logger.warning(f"Schema validation failed: {validation_error}")
    extracted_text = result_data["choices"][0]["message"]["content"]
```

### Error Scenarios

**1. API Key Missing**
```python
if not settings.mistral_api_key:
    raise ValueError("Mistral API key not configured")
```

**2. API Error (401, 429, 500)**
```python
except httpx.HTTPError as e:
    logger.error(f"Mistral OCR API error: {e}")
    raise ValueError(f"Mistral OCR failed: {str(e)}")
```

**3. Timeout**
```python
async with httpx.AsyncClient(timeout=60.0) as client:
    # 60 second timeout for large documents
```

**4. Invalid Response**
```python
except Exception as e:
    logger.error(f"Mistral OCR unexpected error: {e}")
    raise ValueError(f"OCR processing failed: {str(e)}")
```

## Alternative: BBox Annotation

If you need pixel-level positioning instead of cleaned text:

```python
"annotations": ["bbox_annotation"]  # Instead of document_annotation
```

**Returns**:
```json
{
  "bboxes": [
    {
      "text": "Patient Name:",
      "bbox": [100, 50, 250, 75],  # [x1, y1, x2, y2]
      "confidence": 0.98
    },
    {
      "text": "John Doe",
      "bbox": [260, 50, 350, 75],
      "confidence": 0.95
    }
  ]
}
```

**Use cases**:
- Form field extraction with exact positions
- Custom layout analysis
- Document similarity comparison
- Redaction positioning

## Testing Document Annotation

### Test Script

```bash
# Set API key
export MISTRAL_API_KEY="your_key_here"

# Upload scanned PDF with enhanced extraction
curl -X POST http://localhost:8000/api/upload \
  -F "file=@scanned_medical_report.pdf" \
  -F "use_ocr=true"

# Response includes:
# - text: Extracted content
# - extraction_method: "mistral_ocr"
# - text_length: Character count
```

### Sample Test Documents

Create test PDFs:
1. Scanned lab report (1 page)
2. Medical form with tables (2-3 pages)
3. Handwritten clinical note
4. Complex multi-column document

Expected results:
- Tables converted to Markdown
- Formatting preserved
- Handwriting recognized (with varying accuracy)
- Processing time: 2-5 seconds per page

## Summary

| Aspect | Details |
|--------|---------|
| **Location** | Backend only (`text_extraction.py`) |
| **Schema** | Pydantic models in `schemas.py` |
| **Request Format** | JSON with base64 PDF + document_annotation flag |
| **Response Format** | Structured text in `choices[0].message.content` |
| **UI Control** | "Enhanced Extraction" checkbox in FileUpload |
| **Cost** | $1-2 per 1,000 pages |
| **Processing Time** | 2-5 seconds per page |
| **Best For** | Scanned PDFs, tables, handwriting, complex layouts |

---

**Key Takeaway**: Document annotation is a high-level OCR mode that returns cleaned, structured text. The schema is simple (text in message content), but the AI does heavy lifting to preserve document structure, reconstruct tables, and handle complex layouts.
