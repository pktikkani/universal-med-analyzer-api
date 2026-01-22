# Universal Medical Text Analyzer API

FastAPI-based backend for medical text analysis with intelligent model management optimized for Apple M4 Max.

## Features

- **6 Core Models Pre-loaded**: Disease, Pharma, Anatomy, Pathology, Genomic, and PII detection
- **M4 Max Optimization**: Leverages Metal Performance Shaders (MPS) for GPU acceleration
- **Intelligent Model Management**: Automatic pre-loading of core models with ~12-15GB RAM usage
- **Multi-format Support**: PDF, DOCX, TXT with hybrid text extraction
- **Optional Mistral OCR**: Advanced OCR for scanned/complex documents
- **Turso Database**: Edge database for persistent analysis storage
- **Export Formats**: JSON, CSV export capabilities

## Prerequisites

- Python 3.12+
- UV package manager (`curl -LsSf https://astral.sh/uv/install.sh | sh`)
- Apple M4 Max (or any Mac with Metal support)
- 128GB RAM recommended (minimum 16GB)
- Turso account (free tier works)
- Optional: Mistral API key for OCR

## Quick Start

```bash
# 1. Install dependencies
uv sync

# 2. Configure .env file with your Turso credentials
cp .env.example .env
# Edit .env and add your TURSO_TOKEN

# 3. Run the API
./run.sh
```

Visit http://localhost:8000/docs for interactive API documentation.

## API Endpoints

- `POST /api/upload` - Upload file and extract text
- `POST /api/analyze` - Analyze text with selected model
- `GET /api/models/` - List all available models
- `GET /api/export/{id}/json` - Export results as JSON
- `GET /api/export/{id}/csv` - Export results as CSV

See full documentation at `/docs` endpoint.

## Model Catalog

### Core Models (Pre-loaded on startup)
- Disease Recognition Model
- Pharmaceutical Identifier
- Medical Anatomy Detector
- Pathology Detector
- Genomic Entity Extractor
- PII Detection System

### Optional Models (Load on-demand)
- Protein Identifier
- Chemical Compound Detector
- Oncology Entity Detector
- Species Identifier

## M4 Max Optimization

- Uses MPS (Metal Performance Shaders) for GPU acceleration
- Pre-loads all 6 core models on startup (~14-16GB RAM)
- Instant model switching
- Optimized for 128GB RAM

## License

MIT License

---

Built with FastAPI, OpenMed, and optimized for Apple M4 Max =€
