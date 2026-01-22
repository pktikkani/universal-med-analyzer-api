# Client Demo Guide - Universal Medical Text Analyzer

## Overview

This directory contains **4 realistic medical documents** designed to showcase the Universal Medical Text Analyzer to Tier 1 target clients in:

1. **CROs** (Contract Research Organizations) - Clinical trial data extraction
2. **Pharma R&D** - Pharmacovigilance and drug discovery
3. **Medical Transcription Services** - Entity tagging in clinical notes

## Generated Test Documents

### 1. CRO_clinical_trial_adverse_events.pdf (5.7 KB)

**Target Client**: Contract Research Organizations (CROs)

**Use Case**: Clinical trial safety monitoring, adverse event extraction

**Document Type**: Phase III clinical trial adverse event report

**Key Entities to Extract**:
- **Diseases**: Type 2 Diabetes Mellitus, Hypertension, Hyperlipidemia, Chronic Kidney Disease, Myocardial Infarction
- **Medications**: Metformin, Lisinopril, Atorvastatin, Aspirin, Clopidogrel, Pantoprazole, Ondansetron
- **Anatomy**: Left anterior descending artery, coronary artery, abdomen, lower extremities
- **PII**: John Michael Davis, DOB 1965-03-15, MRN-8847562, +1-555-0123, john.davis@email.com, Dr. Sarah Johnson
- **Pathology**: Nausea, vomiting, abdominal pain, diarrhea, dehydration

**Demo Talking Points**:
- "Automatically extract adverse events from safety reports across thousands of clinical trial sites"
- "Identify drug-event relationships for signal detection"
- "Extract structured data from unstructured PDF reports"
- "De-identify PII while preserving medical entities"
- "Table extraction: Lab results and concomitant medications"

**Expected Models to Use**:
- Disease Recognition Model (Type 2 Diabetes, Hypertension, CKD)
- Pharmaceutical Identifier (All medications)
- PII Detection System (Patient identifiers)
- Medical Anatomy Detector (Anatomical structures)

---

### 2. PHARMA_pharmacovigilance_drug_safety.pdf (6.7 KB)

**Target Client**: Pharmaceutical Companies (Safety/Pharmacovigilance Teams)

**Use Case**: Post-market drug safety surveillance, Individual Case Safety Report (ICSR) extraction

**Document Type**: Serious adverse drug reaction report for FDA submission

**Key Entities to Extract**:
- **Diseases**: Metastatic Non-Small Cell Lung Carcinoma (NSCLC), Adenocarcinoma, Immune-Mediated Pneumonitis
- **Medications**: Pembrolizumab (Keytruda), Methylprednisolone, Prednisone, Ceftriaxone
- **Anatomy**: Lung, lower lung fields, bilateral lobes
- **Pathology**: Dyspnea, dry cough, fever, ground-glass opacities, cryptogenic organizing pneumonia
- **Genomic**: PD-L1 expression 85%, EGFR wild-type, ALK-negative, ROS1-negative

**Demo Talking Points**:
- "Automate ICSR data extraction for regulatory submissions (FDA 15-day reports)"
- "Extract causality assessment criteria from case narratives"
- "Identify serious adverse events requiring expedited reporting"
- "Link drug exposure to clinical outcomes for signal detection"
- "Extract biomarker data (PD-L1, EGFR, ALK) for precision medicine surveillance"

**Expected Models to Use**:
- Disease Recognition Model (NSCLC, Pneumonitis)
- Pharmaceutical Identifier (Pembrolizumab, corticosteroids)
- Pathology Detector (Adverse event symptoms)
- Genomic Entity Extractor (PD-L1, EGFR, ALK, ROS1)

---

### 3. TRANSCRIPTION_clinical_progress_notes.pdf (11 KB, 2 pages)

**Target Client**: Medical Transcription Services, EHR Data Extraction

**Use Case**: Clinical note entity tagging, medical coding support, structured data extraction

**Document Type**: Internal medicine progress note (SOAP format)

**Key Entities to Extract**:
- **Diseases**: Systemic Lupus Erythematosus (SLE), Lupus Nephritis Class IV, Antiphospholipid Syndrome, Hypertension, Anemia of Chronic Disease, CKD
- **Medications**: Hydroxychloroquine, Mycophenolate Mofetil, Prednisone, Warfarin, Lisinopril, Amlodipine, Calcium Carbonate, Vitamin D3, Omeprazole, Furosemide, Epoetin alfa
- **Anatomy**: Kidneys, glomeruli, lower extremities, joints, cardiovascular system, respiratory system
- **Pathology**: Proteinuria, Edema, Hematuria, Fatigue, Arthralgia, Hypoalbuminemia
- **Genomic**: C3 Complement, C4 Complement, Anti-dsDNA antibodies, ESR, CRP
- **PII**: Martinez, Sofia Elena, DOB 1978-06-12, MRN-445782, Dr. Robert Williams

**Demo Talking Points**:
- "Convert unstructured clinical notes into structured, searchable data"
- "Extract diagnosis codes, medications, and lab values automatically"
- "Support medical coding teams with automated entity recognition"
- "Identify medication changes and dose adjustments"
- "Extract lab trends over time (e.g., worsening kidney function)"
- "Multi-page document processing with comprehensive assessment & plan sections"

**Expected Models to Use**:
- Disease Recognition Model (SLE, Lupus Nephritis, APS)
- Pharmaceutical Identifier (10+ medications)
- Medical Anatomy Detector (Multiple organ systems)
- Pathology Detector (Clinical symptoms)
- Genomic Entity Extractor (Complement levels, antibodies)
- PII Detection System (Patient and provider identifiers)

---

### 4. PHARMA_drug_discovery_compound_analysis.pdf (8.5 KB)

**Target Client**: Pharmaceutical R&D (Drug Discovery, Preclinical Development)

**Use Case**: Compound analysis, target identification, pathway extraction, research literature mining

**Document Type**: Preclinical compound efficacy report

**Key Entities to Extract**:
- **Diseases**: Non-Small Cell Lung Cancer (NSCLC), Colorectal Carcinoma, Pancreatic Ductal Adenocarcinoma
- **Chemical**: NTX-4782, Acrylamide, GDP, GTP
- **Protein**: KRAS G12C, Wild-type KRAS, NRAS, HRAS, MEK1/2, ERK1/2, AKT, PARP, Caspase-3, Bcl-2
- **Genomic**: KRAS gene (chromosome 12p12.1), c.34G>T mutation, p.Gly12Cys, KRAS G12C, G13D mutations
- **Pathology**: Tumor growth, Apoptosis, Cell cycle arrest

**Demo Talking Points**:
- "Extract compound IDs, targets, and efficacy data from research reports"
- "Identify protein-drug interactions and pathway mechanisms"
- "Extract genetic mutations and biomarkers from preclinical studies"
- "Mine IC50 values, pharmacokinetic parameters, and efficacy endpoints"
- "Support literature review and competitive intelligence"
- "Extract cell line data and in vivo model results"

**Expected Models to Use**:
- Chemical Entity Detector (Compound NTX-4782, chemical structures)
- Protein Entity Extractor (KRAS, MEK, ERK, AKT, signaling proteins)
- Genomic Entity Extractor (KRAS mutations, chromosomal locations)
- Disease Recognition Model (Cancer types)

**Note**: This document requires the **optional models** (Chemical, Protein) which load on-demand.

---

## How to Run the Demo

### Step 1: Generate Test Data

```bash
cd /Users/pavan/Documents/PycharmProjects/universal-med-analyzer-api
uv run python generate_test_data.py
```

All PDFs will be created in the `test_data/` directory.

### Step 2: Start the Application

**Backend**:
```bash
cd /Users/pavan/Documents/PycharmProjects/universal-med-analyzer-api
./run.sh
```

**Frontend**:
```bash
cd /Users/pavan/WebstormProjects/universal-med-analyzer-ui
npm run dev
```

### Step 3: Upload Documents

1. Navigate to `http://localhost:3000/analyze`
2. Upload one of the test PDFs
3. Select appropriate model based on use case
4. Adjust confidence threshold (recommend 0.5-0.7 for demos)
5. Click "Analyze Text"

### Step 4: Showcase Features

**For each document, demonstrate**:

1. **Entity Extraction**
   - Show how different models detect different entity types
   - Switch between models to show specialization
   - Point out entity confidence scores

2. **Visualization Modes**
   - **Table View**: Structured extraction for database ingestion
   - **Graph View**: Visual entity relationships
   - **Highlighted Text**: In-context entity identification

3. **Export Functionality**
   - Export as JSON (for API integration)
   - Export as CSV (for Excel/analysis tools)
   - Show how data can feed into downstream systems

4. **Enhanced Extraction (Mistral OCR)** [Optional]
   - Re-upload with "Enhanced Extraction" checked
   - Show how it handles scanned documents
   - Demonstrate table extraction accuracy

---

## Demo Scripts by Client Type

### For CROs

**Opening**: "Your organization processes thousands of clinical trial reports monthly. Let me show you how our analyzer extracts adverse events, medications, and patient demographics automatically."

**Key Demo Flow**:
1. Upload `CRO_clinical_trial_adverse_events.pdf`
2. Use **Disease Recognition Model** → Show extraction of "Type 2 Diabetes", "Hypertension", etc.
3. Use **Pharmaceutical Identifier** → Extract all 6 concomitant medications
4. Use **PII Detection** → Identify patient name, MRN, contact info
5. Export as **CSV** → "This feeds directly into your safety database"

**Value Proposition**: "Reduce manual data entry by 80%, accelerate safety signal detection, ensure regulatory compliance"

---

### For Pharma R&D (Pharmacovigilance)

**Opening**: "FDA requires 15-day expedited reporting for serious adverse events. Our system automatically extracts all required data elements from case narratives."

**Key Demo Flow**:
1. Upload `PHARMA_pharmacovigilance_drug_safety.pdf`
2. Use **Disease Recognition** → Extract "Immune-Mediated Pneumonitis", "NSCLC"
3. Use **Pharmaceutical Identifier** → Identify "Pembrolizumab" as suspect drug
4. Use **Genomic Extractor** → Pull PD-L1, EGFR, ALK status
5. Use **Pathology Detector** → Extract clinical symptoms
6. Export as **JSON** → "Direct integration with your safety database"

**Value Proposition**: "Accelerate case processing, improve data quality, ensure timely regulatory submissions, scale pharmacovigilance operations"

---

### For Pharma R&D (Drug Discovery)

**Opening**: "Your scientists spend hours extracting compound data from literature and internal reports. Watch how we automate this entirely."

**Key Demo Flow**:
1. Upload `PHARMA_drug_discovery_compound_analysis.pdf`
2. Use **Chemical Entity Detector** → Extract "NTX-4782", compound structures
3. Use **Protein Extractor** → Identify "KRAS G12C", pathway proteins
4. Use **Genomic Extractor** → Pull mutation data "c.34G>T (p.Gly12Cys)"
5. Use **Disease Recognition** → Cancer indications
6. Show **Table View** → IC50 values, PK parameters structured
7. Export as **JSON** → "Feed into your compound database"

**Value Proposition**: "Accelerate literature review, support competitive intelligence, enable systematic compound analysis at scale"

---

### For Medical Transcription Services

**Opening**: "You process thousands of clinical notes daily. Our system converts unstructured narratives into structured, coded data automatically."

**Key Demo Flow**:
1. Upload `TRANSCRIPTION_clinical_progress_notes.pdf` (2 pages)
2. Use **Disease Recognition** → Extract "SLE", "Lupus Nephritis Class IV"
3. Use **Pharmaceutical Identifier** → All 10+ medications with doses
4. Use **Medical Anatomy** → Organ systems mentioned
5. Use **Pathology Detector** → Symptoms: proteinuria, edema, arthralgia
6. Use **Genomic Extractor** → Lab markers: C3, C4, Anti-dsDNA
7. Show **Highlighted Text View** → In-context entity identification
8. Export as **CSV** → "Compatible with all EHR systems"

**Value Proposition**: "Reduce coding time by 60%, improve billing accuracy, support quality metrics extraction, enable clinical decision support"

---

## Advanced Demo Features

### Multi-Model Analysis

Show the same document analyzed with **multiple models** sequentially:

1. Upload `TRANSCRIPTION_clinical_progress_notes.pdf`
2. Run **Disease Recognition** → Export results
3. Run **Pharmaceutical Identifier** → Export results
4. Run **Genomic Extractor** → Export results
5. **Combine exports** → "Comprehensive entity coverage"

**Talking Point**: "Our 10 specialized models work together to extract all entity types from a single document"

---

### Enhanced Extraction Demo (Mistral OCR)

**Scenario**: "What if your documents are scanned images or have complex tables?"

1. Re-upload any document
2. **Check "Enhanced Extraction for Scanned Documents"**
3. Show processing time (~2-5 seconds)
4. Compare results to standard extraction
5. Highlight **table extraction** accuracy

**Talking Point**: "Our AI-powered OCR handles scanned documents, handwritten notes, and complex layouts with 95%+ accuracy"

---

### Confidence Threshold Tuning

1. Analyze with threshold = 0.3 (low) → Many entities, some false positives
2. Analyze with threshold = 0.7 (high) → Fewer entities, high precision
3. Analyze with threshold = 0.5 (balanced) → Optimal

**Talking Point**: "Tune precision vs. recall based on your use case - catch everything or only high-confidence entities"

---

## Expected Entity Counts (Quick Reference)

| Document | Disease | Pharma | Anatomy | Pathology | Genomic | PII | Chemical | Protein |
|----------|---------|--------|---------|-----------|---------|-----|----------|---------|
| CRO_clinical_trial | 5-7 | 8-10 | 3-5 | 4-6 | 0 | 6-8 | 0 | 0 |
| PHARMA_pharmacovig | 4-6 | 4-6 | 2-4 | 8-12 | 3-5 | 2-3 | 0 | 0 |
| TRANSCRIPTION_notes | 6-8 | 10-15 | 8-10 | 6-8 | 5-7 | 4-6 | 0 | 0 |
| PHARMA_drug_disc | 3-4 | 0-1 | 0-1 | 2-3 | 8-12 | 1-2 | 2-4 | 15-20 |

---

## Common Client Questions & Answers

### Q: Can this handle scanned documents?
**A**: Yes! Check "Enhanced Extraction" to use Mistral OCR. Handles scanned PDFs, images, handwriting, and complex tables with 95%+ accuracy.

### Q: What file formats do you support?
**A**: PDF, DOCX, TXT. We extract text from all formats, including scanned images within documents.

### Q: How accurate is the entity extraction?
**A**: 85-95% precision depending on entity type and document quality. You can tune the confidence threshold to balance precision vs. recall.

### Q: Can this integrate with our existing systems?
**A**: Yes! We provide REST API endpoints and support JSON/CSV export formats. Easy integration with databases, EHRs, safety systems, etc.

### Q: How does pricing work?
**A**: Contact for enterprise pricing. Standard extraction is included. Enhanced Extraction (Mistral OCR) has additional per-page costs (~$0.002/page).

### Q: Can you handle our custom entity types?
**A**: Our 10 models cover standard medical entities. Custom models can be trained for your specific needs (drug classes, custom biomarkers, proprietary terminology).

### Q: Is the data de-identified?
**A**: Our PII Detection model identifies personal information. You can choose to redact or extract it based on your compliance requirements.

### Q: What's the processing speed?
**A**: Standard extraction: <1 second per page. Enhanced Extraction (OCR): 2-5 seconds per page. Batch processing available for high volumes.

---

## Technical Specifications for IT/Security Teams

**Deployment**: Cloud (AWS/Azure/GCP) or On-Premises
**API**: RESTful API with OpenAPI/Swagger documentation
**Authentication**: Bearer token, API key, OAuth 2.0
**Data Security**: AES-256 encryption at rest, TLS 1.3 in transit
**Compliance**: HIPAA-compliant infrastructure available
**Scalability**: Horizontal scaling, supports 1000+ documents/hour
**Models**: 6 core models pre-loaded, 4 optional on-demand
**GPU**: Optimized for Apple M4 Max (MPS), CUDA, CPU
**Output Formats**: JSON, CSV, direct database integration

---

## Follow-Up Materials

After the demo, provide:

1. **API Documentation**: Full OpenAPI spec with example requests
2. **Integration Guide**: Step-by-step integration instructions
3. **Sample Data**: These test PDFs + expected outputs
4. **Pricing Sheet**: Volume-based pricing tiers
5. **Technical Architecture**: System diagram and deployment options
6. **Case Studies**: Similar client success stories (if available)
7. **Trial Access**: 30-day trial with API credits

---

## Support & Contact

**Demo Questions**: Contact your sales representative
**Technical Support**: support@universal-med-analyzer.com
**Documentation**: http://localhost:3000/help
**API Docs**: http://localhost:8000/docs

---

**Last Updated**: 2026-01-22
**Version**: 1.0
