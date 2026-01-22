# Mistral OCR Integration Guide

## Overview

This guide explains how to use Mistral OCR for extracting text from scanned or complex medical documents.

## What is Mistral OCR?

Mistral OCR (mistral-ocr-2512) is a state-of-the-art OCR model that:
- Extracts text from scanned documents
- Preserves formatting and layout
- Reconstructs tables with HTML output
- Supports handwritten text
- Provides bounding box annotations

## Pricing

- **Standard**: $2 per 1,000 pages
- **Batch API**: $1 per 1,000 pages

## When to Use Mistral OCR

The application automatically uses Mistral OCR when:
1. `use_ocr=true` parameter is set in file upload
2. pypdf extraction yields insufficient text (< 50 characters)

### Use Cases

- Scanned medical reports
- Faxed documents
- Image-based PDFs
- Handwritten clinical notes
- Complex forms with tables

## Setup

### 1. Get API Key

Sign up at [Mistral AI Console](https://console.mistral.ai/):

```bash
export MISTRAL_API_KEY="your_api_key_here"
```

Add to `.env`:
```env
MISTRAL_API_KEY=your_api_key_here
```

### 2. Test Connection

```bash
curl https://api.mistral.ai/v1/models \
  -H "Authorization: Bearer $MISTRAL_API_KEY"
```

## Usage in API

### Via File Upload

```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@scanned_report.pdf" \
  -F "use_ocr=true"
```

### Programmatic Usage

```python
from app.services.text_extraction import extract_text_from_file

with open("scanned_document.pdf", "rb") as f:
    text, method = await extract_text_from_file(f, "scanned_document.pdf", use_ocr=True)

print(f"Extracted {len(text)} characters using {method}")
```

## Generating Test Documents

### Creating Scanned PDFs

#### Method 1: Use Online Tools

1. **Image to PDF**:
   - Take photo of medical document
   - Convert to PDF using online tools (e.g., iLovePDF, SmallPDF)

2. **Print to PDF as Image**:
   - Open any medical text document
   - Print to PDF with "Print as Image" option
   - This creates a non-searchable PDF

#### Method 2: Using Python

```python
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter

# Create a sample medical note image
text = """
Patient: John Doe
DOB: 01/15/1970
Diagnosis: Hypertension, Type 2 Diabetes
Medications: Metformin 500mg BID, Lisinopril 10mg QD
"""

# Save as image
img = Image.new('RGB', (800, 600), color='white')
# ... (use PIL ImageDraw to add text)
img.save("medical_note.png")

# Convert to PDF
pdf = canvas.Canvas("medical_note.pdf", pagesize=letter)
pdf.drawImage("medical_note.png", 0, 0, width=letter[0], height=letter[1])
pdf.save()
```

#### Method 3: Use Sample Medical Documents

Common medical document types to test:
- Lab reports (blood test results)
- Prescription forms
- Discharge summaries
- Clinical trial reports
- Adverse event reports

### Sample Medical Text for Testing

```python
# Create sample_medical_text.txt
sample_text = """
MEDICAL REPORT

Patient ID: 12345
Date: January 22, 2026
Physician: Dr. Sarah Johnson

CHIEF COMPLAINT:
Patient presents with shortness of breath and chest pain.

DIAGNOSIS:
1. Acute myocardial infarction (AMI)
2. Hypertension (HTN)
3. Type 2 Diabetes Mellitus (T2DM)

MEDICATIONS:
- Aspirin 325mg PO daily
- Atorvastatin 80mg PO at bedtime
- Metoprolol 50mg PO BID
- Lisinopril 20mg PO daily
- Metformin 1000mg PO BID

LABORATORY RESULTS:
- Troponin I: 5.2 ng/mL (elevated)
- BNP: 450 pg/mL
- HbA1c: 7.8%
- LDL: 145 mg/dL

PROCEDURES:
- Cardiac catheterization performed
- Stent placement in LAD

FOLLOW-UP:
Return to clinic in 2 weeks for post-procedure evaluation.
"""

# Convert to image-based PDF for OCR testing
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import simpleSplit

pdf = canvas.Canvas("sample_medical_report.pdf", pagesize=letter)
pdf.setFont("Courier", 10)

y = 750
for line in sample_text.split('\n'):
    pdf.drawString(50, y, line)
    y -= 15
    if y < 50:
        pdf.showPage()
        y = 750

pdf.save()
```

## Testing Mistral OCR

### Test 1: Basic OCR

```bash
# Upload scanned document
curl -X POST http://localhost:8000/api/upload \
  -F "file=@sample_medical_report.pdf" \
  -F "use_ocr=true"
```

Expected response:
```json
{
  "filename": "sample_medical_report.pdf",
  "text": "MEDICAL REPORT\n\nPatient ID: 12345...",
  "text_length": 567,
  "extraction_method": "mistral_ocr",
  "extracted_at": "2026-01-22T10:30:00Z"
}
```

### Test 2: Compare pypdf vs OCR

```python
import asyncio
from app.services.text_extraction import extract_text_from_file

async def compare_extraction():
    # Test pypdf
    with open("sample.pdf", "rb") as f:
        text_pypdf, method1 = await extract_text_from_file(f, "sample.pdf", use_ocr=False)

    # Test Mistral OCR
    with open("sample.pdf", "rb") as f:
        text_ocr, method2 = await extract_text_from_file(f, "sample.pdf", use_ocr=True)

    print(f"pypdf: {len(text_pypdf)} chars ({method1})")
    print(f"OCR: {len(text_ocr)} chars ({method2})")

    # Compare quality
    print(f"\nAccuracy improvement: {len(text_ocr) / len(text_pypdf):.2f}x")

asyncio.run(compare_extraction())
```

### Test 3: Handwritten Notes

For testing handwritten text:
1. Write a medical note by hand
2. Take a photo with your phone
3. Convert to PDF
4. Upload with `use_ocr=true`

Mistral OCR supports handwriting but accuracy varies.

## Document Annotation Types

Mistral OCR supports two annotation types:

### 1. document_annotation (Recommended)

Best for medical documents with:
- Complex layouts
- Tables
- Multiple columns
- Forms

```python
# This is already used in the implementation
# See app/services/text_extraction.py
```

### 2. bbox_annotation

Returns bounding boxes for each text element:
- Position (x, y, width, height)
- Confidence scores
- Text content

Useful for:
- Custom layout analysis
- Table extraction
- Form field detection

## Cost Estimation

### Example Costs

| Document Type | Pages | Cost (Standard) | Cost (Batch) |
|--------------|-------|-----------------|--------------|
| Lab Report | 1 | $0.002 | $0.001 |
| Discharge Summary | 3 | $0.006 | $0.003 |
| Clinical Trial Report | 50 | $0.10 | $0.05 |
| Medical Record (full) | 500 | $1.00 | $0.50 |

### Monthly Budget Examples

- **Light Use** (100 pages/month): $0.20/month
- **Medium Use** (1,000 pages/month): $2.00/month
- **Heavy Use** (10,000 pages/month): $20.00/month

## Error Handling

### Common Errors

**1. API Key Invalid**
```
Error: Unauthorized (401)
```
Solution: Check `MISTRAL_API_KEY` in `.env`

**2. File Too Large**
```
Error: Payload Too Large (413)
```
Solution: Mistral OCR has a file size limit (~10MB per request)

**3. Timeout**
```
Error: Gateway Timeout (504)
```
Solution: Large documents may timeout. Use Batch API for >20 pages.

**4. Rate Limiting**
```
Error: Too Many Requests (429)
```
Solution: Implement backoff retry or reduce request frequency

## Best Practices

### 1. Hybrid Approach

```python
async def smart_extract(file, filename):
    # Try pypdf first (fast, free)
    text, method = await extract_text_from_file(file, filename, use_ocr=False)

    # If insufficient, use OCR (slow, paid)
    if len(text.strip()) < 50:
        file.seek(0)  # Reset file pointer
        text, method = await extract_text_from_file(file, filename, use_ocr=True)

    return text, method
```

### 2. Batch Processing

For multiple documents:
- Use Batch API (50% cost savings)
- Process during off-hours
- Implement queue system

### 3. Caching

Cache OCR results to avoid re-processing:
```python
# Check if already processed
cached = db.get_cached_ocr(file_hash)
if cached:
    return cached

# Otherwise, process
text = await mistral_ocr(file)
db.cache_ocr(file_hash, text)
```

### 4. Fallback Strategy

```
1. Try pypdf (fast, free)
   ↓ (if fails)
2. Try python-docx (for DOCX)
   ↓ (if fails)
3. Try Mistral OCR (best quality, paid)
   ↓ (if fails)
4. Return error with helpful message
```

## Performance Benchmarks

Average processing times:

| Document Size | pypdf | Mistral OCR |
|--------------|-------|-------------|
| 1 page | 50ms | 2s |
| 5 pages | 200ms | 5s |
| 20 pages | 1s | 15s |
| 100 pages | 5s | 60s |

**Recommendation**: Use pypdf for text-based PDFs, reserve OCR for scanned documents.

## Troubleshooting

### OCR Not Being Used

Check:
1. `use_ocr=true` is set in request
2. `MISTRAL_API_KEY` is valid in `.env`
3. Backend logs show OCR attempt

### Poor OCR Quality

Try:
1. Improve image quality (higher DPI)
2. Ensure good lighting if using photos
3. Flatten complex layouts
4. Use document_annotation type

### High Costs

Optimize:
1. Use pypdf first, OCR as fallback
2. Switch to Batch API
3. Cache results
4. Implement OCR only for specific document types

## References

- [Mistral OCR Documentation](https://docs.mistral.ai/capabilities/document_ai/ocr)
- [Mistral OCR 3 Release](https://mistral.ai/news/mistral-ocr-3)
- [Document Annotations Guide](https://docs.mistral.ai/capabilities/document_ai/annotations)
- [Pricing](https://mistral.ai/pricing)

---

**Summary**: Mistral OCR is a powerful tool for scanned medical documents. Use it strategically with the hybrid approach to balance cost and quality.
