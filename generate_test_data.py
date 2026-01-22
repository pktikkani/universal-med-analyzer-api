#!/usr/bin/env python3
"""
Generate test medical documents for client demos.

Target Industries:
1. CROs - Clinical trial data extraction
2. Pharma R&D - Pharmacovigilance, drug discovery
3. Medical Transcription - Entity tagging in notes
"""

from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime, timedelta
import random
from pathlib import Path


# Create output directory
OUTPUT_DIR = Path("test_data")
OUTPUT_DIR.mkdir(exist_ok=True)


def generate_clinical_trial_report():
    """
    CRO Use Case: Clinical trial adverse event report
    Entities: Disease, Pharma, Anatomy, PII
    """
    filename = OUTPUT_DIR / "CRO_clinical_trial_adverse_events.pdf"
    doc = SimpleDocTemplate(str(filename), pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1a1a1a'),
        spaceAfter=30,
        alignment=TA_CENTER
    )

    story.append(Paragraph("CLINICAL TRIAL ADVERSE EVENT REPORT", title_style))
    story.append(Spacer(1, 0.3*inch))

    # Header info
    header_data = [
        ["Study ID:", "CT-2026-DIABETES-001", "Site:", "Memorial Hospital"],
        ["Protocol:", "Phase III Metformin XR", "Investigator:", "Dr. Sarah Johnson"],
        ["Subject ID:", "SUB-10234", "Date:", "2026-01-22"],
    ]

    header_table = Table(header_data, colWidths=[1.2*inch, 2.3*inch, 1*inch, 2*inch])
    header_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    story.append(header_table)
    story.append(Spacer(1, 0.3*inch))

    # Patient Demographics
    story.append(Paragraph("<b>PATIENT DEMOGRAPHICS</b>", styles['Heading2']))

    demo_text = """
    <b>Name:</b> John Michael Davis<br/>
    <b>DOB:</b> 1965-03-15 (Age: 60)<br/>
    <b>Gender:</b> Male<br/>
    <b>MRN:</b> MRN-8847562<br/>
    <b>Contact:</b> +1-555-0123, john.davis@email.com<br/>
    <b>Address:</b> 123 Maple Street, Boston, MA 02108
    """
    story.append(Paragraph(demo_text, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Medical History
    story.append(Paragraph("<b>MEDICAL HISTORY</b>", styles['Heading2']))

    history_text = """
    The patient has a 10-year history of Type 2 Diabetes Mellitus, currently managed with
    Metformin 1000mg BID. Additional comorbidities include Hypertension (controlled with
    Lisinopril 20mg daily) and Hyperlipidemia (Atorvastatin 40mg HS). Previous myocardial
    infarction in 2018, with coronary artery stent placement in the left anterior descending artery.
    Patient also has chronic kidney disease stage 2 (eGFR 75 mL/min/1.73m²).
    """
    story.append(Paragraph(history_text, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Adverse Event Details
    story.append(Paragraph("<b>ADVERSE EVENT DETAILS</b>", styles['Heading2']))

    ae_text = """
    <b>Event Date:</b> 2026-01-18<br/>
    <b>Severity:</b> Grade 2 (Moderate)<br/>
    <b>Description:</b> Patient presented to clinic with complaints of severe nausea, vomiting,
    and abdominal pain 72 hours after initiating study drug (Metformin XR 2000mg). Symptoms
    included diarrhea (3-4 episodes per day), decreased appetite, and mild dehydration.
    No fever, no hematochezia, no melena.<br/><br/>

    <b>Physical Examination:</b><br/>
    Vital Signs: BP 138/88 mmHg, HR 92 bpm, Temp 37.1°C, RR 18/min<br/>
    Cardiovascular: Regular rhythm, no murmurs<br/>
    Respiratory: Clear breath sounds bilaterally<br/>
    Abdomen: Mild diffuse tenderness, no guarding, no rebound, bowel sounds present<br/>
    Extremities: No edema in lower extremities
    """
    story.append(Paragraph(ae_text, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Lab Results Table
    story.append(Paragraph("<b>LABORATORY RESULTS</b>", styles['Heading2']))

    lab_data = [
        ["Test", "Result", "Normal Range", "Status"],
        ["Hemoglobin", "13.2 g/dL", "13.5-17.5", "Low"],
        ["WBC", "8.5 × 10³/μL", "4.5-11.0", "Normal"],
        ["Platelets", "245 × 10³/μL", "150-400", "Normal"],
        ["Creatinine", "1.3 mg/dL", "0.7-1.3", "High Normal"],
        ["eGFR", "68 mL/min/1.73m²", ">90", "Reduced"],
        ["Glucose (fasting)", "165 mg/dL", "70-100", "Elevated"],
        ["HbA1c", "7.9%", "<5.7%", "Elevated"],
        ["AST", "28 U/L", "10-40", "Normal"],
        ["ALT", "32 U/L", "10-40", "Normal"],
    ]

    lab_table = Table(lab_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    lab_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a5568')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')]),
    ]))

    story.append(lab_table)
    story.append(Spacer(1, 0.2*inch))

    # Concomitant Medications
    story.append(Paragraph("<b>CONCOMITANT MEDICATIONS</b>", styles['Heading2']))

    med_data = [
        ["Medication", "Dose", "Frequency", "Indication"],
        ["Lisinopril", "20mg", "Daily", "Hypertension"],
        ["Atorvastatin", "40mg", "HS", "Hyperlipidemia"],
        ["Aspirin", "81mg", "Daily", "Cardioprotection"],
        ["Clopidogrel", "75mg", "Daily", "Post-stent prophylaxis"],
        ["Pantoprazole", "40mg", "Daily", "GERD"],
    ]

    med_table = Table(med_data, colWidths=[2*inch, 1.2*inch, 1.2*inch, 2.1*inch])
    med_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#4a5568')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')]),
    ]))

    story.append(med_table)
    story.append(Spacer(1, 0.2*inch))

    # Assessment
    story.append(Paragraph("<b>ASSESSMENT & ACTION TAKEN</b>", styles['Heading2']))

    assessment_text = """
    <b>Causality Assessment:</b> Probable relationship to study drug (Metformin XR)<br/>
    <b>Action Taken:</b> Study drug temporarily discontinued. Patient treated with IV fluids
    (Normal Saline 1L over 4 hours) and Ondansetron 8mg IV for nausea. Symptoms resolved
    within 48 hours.<br/>
    <b>Outcome:</b> Resolved with sequelae - patient restarted on lower dose (1000mg daily)<br/>
    <b>Reported to IRB:</b> Yes, 2026-01-19<br/>
    <b>Reported to Sponsor:</b> Yes, 2026-01-19<br/>
    <b>SAE Classification:</b> No (does not meet serious criteria)
    """
    story.append(Paragraph(assessment_text, styles['Normal']))
    story.append(Spacer(1, 0.3*inch))

    # Investigator signature
    sig_text = """
    <br/><br/>
    _________________________________<br/>
    Dr. Sarah Johnson, Principal Investigator<br/>
    Date: 2026-01-22<br/>
    Contact: sjohnson@memorialhospital.org
    """
    story.append(Paragraph(sig_text, styles['Normal']))

    doc.build(story)
    print(f"✓ Generated: {filename}")
    return filename


def generate_pharmacovigilance_report():
    """
    Pharma R&D Use Case: Drug safety / pharmacovigilance report
    Entities: Disease, Pharma, Anatomy, Pathology
    """
    filename = OUTPUT_DIR / "PHARMA_pharmacovigilance_drug_safety.pdf"
    doc = SimpleDocTemplate(str(filename), pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#c53030'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    story.append(Paragraph("PHARMACOVIGILANCE SAFETY REPORT", title_style))
    story.append(Paragraph("Serious Adverse Drug Reaction", ParagraphStyle(
        'Subtitle', parent=styles['Normal'], fontSize=12, alignment=TA_CENTER, textColor=colors.HexColor('#c53030')
    )))
    story.append(Spacer(1, 0.3*inch))

    # Case Header
    header_data = [
        ["Case ID:", "PV-2026-00847", "Drug:", "Pembrolizumab (Keytruda®)"],
        ["Report Type:", "Spontaneous", "Manufacturer:", "MerckSharp Oncology"],
        ["Received Date:", "2026-01-20", "Reporter:", "Healthcare Professional"],
        ["Seriousness:", "SERIOUS - Hospitalization", "Expectedness:", "Unlisted (Label)"],
    ]

    header_table = Table(header_data, colWidths=[1.5*inch, 2*inch, 1.3*inch, 2.7*inch])
    header_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#fff5f5')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#c53030')),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    story.append(header_table)
    story.append(Spacer(1, 0.3*inch))

    # Patient Information
    story.append(Paragraph("<b>PATIENT INFORMATION</b>", styles['Heading2']))

    patient_text = """
    <b>Age/Sex:</b> 58-year-old Female<br/>
    <b>Weight:</b> 68 kg | <b>Height:</b> 165 cm | <b>BMI:</b> 24.9<br/>
    <b>Initials:</b> E.M.W. | <b>Patient ID:</b> [Redacted per HIPAA]
    """
    story.append(Paragraph(patient_text, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Indication
    story.append(Paragraph("<b>INDICATION FOR USE</b>", styles['Heading2']))

    indication_text = """
    <b>Diagnosis:</b> Metastatic Non-Small Cell Lung Carcinoma (NSCLC), Stage IV<br/>
    <b>Histology:</b> Adenocarcinoma with PD-L1 expression 85%<br/>
    <b>Mutation Status:</b> EGFR wild-type, ALK-negative, ROS1-negative<br/>
    <b>Treatment Line:</b> First-line monotherapy<br/>
    <b>Prior Therapies:</b> None for metastatic disease
    """
    story.append(Paragraph(indication_text, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Drug Information
    story.append(Paragraph("<b>SUSPECT DRUG INFORMATION</b>", styles['Heading2']))

    drug_data = [
        ["Drug Name", "Dose", "Route", "Frequency", "Start Date", "Stop Date"],
        ["Pembrolizumab\n(Keytruda®)", "200mg", "IV Infusion\n(30 min)", "Q3W", "2025-11-05", "2026-01-15\n(Discontinued)"],
    ]

    drug_table = Table(drug_data, colWidths=[1.5*inch, 0.9*inch, 1.1*inch, 0.9*inch, 1.1*inch, 1.3*inch])
    drug_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#742a2a')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    story.append(drug_table)
    story.append(Spacer(1, 0.2*inch))

    # Adverse Event
    story.append(Paragraph("<b>ADVERSE EVENT DESCRIPTION</b>", styles['Heading2']))

    ae_desc = """
    <b>Event:</b> Immune-Mediated Pneumonitis (Grade 3)<br/>
    <b>Onset Date:</b> 2026-01-12 (Day 68 of treatment, after 3rd infusion)<br/>
    <b>Latency:</b> 7 days post last dose<br/><br/>

    <b>Clinical Presentation:</b><br/>
    Patient presented to emergency department with progressive dyspnea, dry cough, and
    fever (38.5°C) over 5 days. Symptoms began acutely with sudden onset of shortness of
    breath at rest. Patient denied chest pain, hemoptysis, or wheezing. No recent sick
    contacts or travel history.<br/><br/>

    <b>Physical Examination:</b><br/>
    Vitals: BP 135/82 mmHg, HR 108 bpm, RR 24/min, O2 Saturation 88% on room air (improved to 94% on 4L O2)<br/>
    Respiratory: Bilateral crackles in lower lung fields, no wheezes<br/>
    Cardiac: Tachycardic, regular rhythm, no murmurs<br/>
    No peripheral edema, no jugular venous distension
    """
    story.append(Paragraph(ae_desc, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Diagnostic Findings
    story.append(Paragraph("<b>DIAGNOSTIC FINDINGS</b>", styles['Heading2']))

    diagnostics = """
    <b>Chest X-Ray (2026-01-12):</b> Bilateral interstitial infiltrates, no pleural effusion<br/><br/>

    <b>CT Chest with Contrast (2026-01-13):</b><br/>
    - Diffuse ground-glass opacities bilaterally, predominantly in lower lobes<br/>
    - Cryptogenic organizing pneumonia pattern<br/>
    - No pulmonary embolism<br/>
    - No evidence of disease progression (lung masses stable)<br/><br/>

    <b>Laboratory Results:</b><br/>
    - WBC: 12.8 × 10³/μL (elevated, neutrophilia)<br/>
    - CRP: 145 mg/L (markedly elevated, normal <10)<br/>
    - Procalcitonin: 0.08 ng/mL (low, rules out bacterial infection)<br/>
    - D-dimer: Normal<br/>
    - Blood cultures: Negative × 2<br/>
    - COVID-19 PCR: Negative<br/>
    - Respiratory viral panel: Negative
    """
    story.append(Paragraph(diagnostics, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Treatment
    story.append(Paragraph("<b>TREATMENT & OUTCOME</b>", styles['Heading2']))

    treatment = """
    <b>Action Taken:</b><br/>
    1. Pembrolizumab permanently discontinued (2026-01-15)<br/>
    2. High-dose corticosteroids initiated: Methylprednisolone 2mg/kg IV (120mg) daily × 3 days<br/>
    3. Transitioned to Prednisone 60mg PO daily with slow taper over 6 weeks<br/>
    4. Prophylactic antibiotics: Ceftriaxone 1g IV daily (discontinued after cultures negative)<br/>
    5. Oxygen supplementation as needed<br/><br/>

    <b>Clinical Course:</b><br/>
    Patient showed improvement within 72 hours of corticosteroid initiation. Oxygen saturation
    improved to 95% on room air by day 5. Repeat CT chest on day 10 showed partial resolution
    of ground-glass opacities. Patient discharged on day 7 with oral prednisone taper.<br/><br/>

    <b>Outcome:</b> Recovering/Resolving (as of 2026-01-22)<br/>
    <b>Dechallenge:</b> Positive (improvement after drug discontinuation)<br/>
    <b>Rechallenge:</b> Not attempted (contraindicated)
    """
    story.append(Paragraph(treatment, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Causality Assessment
    story.append(Paragraph("<b>CAUSALITY ASSESSMENT</b>", styles['Heading2']))

    causality = """
    <b>WHO-UMC Criteria:</b> Probable/Likely<br/>
    <b>Naranjo Scale:</b> 7 points (Probable)<br/><br/>

    <b>Rationale:</b><br/>
    - Temporal relationship: Onset within expected timeframe for immune-related adverse events<br/>
    - Plausible mechanism: Pembrolizumab-induced immune-mediated inflammation<br/>
    - Dechallenge positive: Clinical improvement after drug discontinuation<br/>
    - Alternative causes ruled out: Infections, malignancy progression, other drugs<br/>
    - Consistent with known safety profile: Pneumonitis is recognized immune-related AE (2-5% incidence)<br/><br/>

    <b>Regulatory Classification:</b><br/>
    - Seriousness: SERIOUS (hospitalization required)<br/>
    - Expectedness: UNLISTED in current product labeling for Grade 3 pneumonitis<br/>
    - Reporting Timeline: Expedited 15-day report to FDA (due 2026-02-04)
    """
    story.append(Paragraph(causality, styles['Normal']))
    story.append(Spacer(1, 0.3*inch))

    # Footer
    footer = """
    <br/><br/>
    <b>Reported By:</b> Dr. Michael Chen, Oncology<br/>
    <b>Safety Officer:</b> Jane Roberts, PharmD - jane.roberts@pharmaco.com<br/>
    <b>Report Date:</b> 2026-01-22<br/>
    <b>MedWatch Reference:</b> FDA-2026-00847
    """
    story.append(Paragraph(footer, ParagraphStyle('Footer', parent=styles['Normal'], fontSize=9)))

    doc.build(story)
    print(f"✓ Generated: {filename}")
    return filename


def generate_medical_transcription():
    """
    Medical Transcription Use Case: Clinical notes with entity tagging
    Entities: Disease, Pharma, Anatomy, Pathology, Genomic, PII
    """
    filename = OUTPUT_DIR / "TRANSCRIPTION_clinical_progress_notes.pdf"
    doc = SimpleDocTemplate(str(filename), pagesize=letter)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=colors.HexColor('#2d3748'),
        spaceAfter=20,
        fontName='Helvetica-Bold'
    )

    story.append(Paragraph("PROGRESS NOTE - INTERNAL MEDICINE", title_style))
    story.append(Spacer(1, 0.2*inch))

    # Header
    header_data = [
        ["Patient:", "Martinez, Sofia Elena", "DOB:", "1978-06-12 (47 yo)"],
        ["MRN:", "MRN-445782", "Date:", "2026-01-22 10:45 AM"],
        ["Attending:", "Dr. Robert Williams", "Location:", "Outpatient Clinic 3B"],
    ]

    header_table = Table(header_data, colWidths=[1*inch, 2.5*inch, 0.8*inch, 2.2*inch])
    header_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    story.append(header_table)
    story.append(Spacer(1, 0.3*inch))

    # Subjective
    story.append(Paragraph("<b>SUBJECTIVE</b>", styles['Heading2']))

    subjective = """
    47-year-old Hispanic female with a history of Systemic Lupus Erythematosus (SLE),
    Lupus Nephritis Class IV, and Antiphospholipid Syndrome presenting for follow-up.
    Patient reports improved joint pain since starting Hydroxychloroquine 400mg daily.
    Denies new rashes, photosensitivity, or oral ulcers. No recent fever, chills, or night sweats.
    <br/><br/>

    Patient complains of persistent fatigue and mild lower extremity edema. States she has been
    compliant with Mycophenolate Mofetil 1000mg BID and Prednisone 10mg daily. Denies hematuria,
    dysuria, or foamy urine. No chest pain, shortness of breath, or palpitations. No neurological
    symptoms including headaches, vision changes, or seizures.
    <br/><br/>

    <b>Review of Systems:</b><br/>
    Constitutional: Fatigue, no weight changes<br/>
    Cardiovascular: No chest pain, no orthopnea, no PND<br/>
    Respiratory: No cough, no dyspnea<br/>
    GI: No nausea, vomiting, diarrhea, or abdominal pain<br/>
    Musculoskeletal: Mild arthralgia in hands and knees, no morning stiffness<br/>
    Skin: No new rashes, no photosensitivity<br/>
    Neuro: No headaches, no visual disturbances
    """
    story.append(Paragraph(subjective, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Objective
    story.append(Paragraph("<b>OBJECTIVE</b>", styles['Heading2']))

    objective = """
    <b>Vital Signs:</b><br/>
    BP: 132/84 mmHg (elevated from baseline 120/75)<br/>
    HR: 76 bpm, regular<br/>
    Temp: 36.8°C<br/>
    RR: 16/min<br/>
    Weight: 62.5 kg (up 2 kg from last visit)<br/>
    O2 Saturation: 98% on room air<br/><br/>

    <b>Physical Examination:</b><br/>
    General: Alert, oriented × 3, appears stated age, no acute distress<br/>
    HEENT: No malar rash, no discoid lesions, no oral ulcers, no alopecia<br/>
    Neck: No lymphadenopathy, no thyromegaly, no JVD<br/>
    Cardiovascular: RRR, normal S1/S2, no murmurs, rubs, or gallops<br/>
    Respiratory: Clear to auscultation bilaterally, no wheezes, rales, or rhonchi<br/>
    Abdomen: Soft, non-tender, non-distended, normal bowel sounds, no hepatosplenomegaly<br/>
    Extremities: 1+ pitting edema bilateral lower extremities to mid-shin, no cyanosis<br/>
    Skin: No active rashes, no vasculitis, no livedo reticularis<br/>
    Musculoskeletal: No synovitis in small joints of hands, full ROM<br/>
    Neurological: Cranial nerves II-XII intact, normal strength 5/5 all extremities, sensation intact
    """
    story.append(Paragraph(objective, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Lab Results
    story.append(Paragraph("<b>LABORATORY DATA (Today)</b>", styles['Heading2']))

    lab_data = [
        ["Test", "Result", "Previous (3mo)", "Normal Range"],
        ["CBC", "", "", ""],
        ["  WBC", "6.2 × 10³/μL", "5.8", "4.5-11.0"],
        ["  Hemoglobin", "11.2 g/dL", "11.8", "12.0-16.0"],
        ["  Platelets", "189 × 10³/μL", "205", "150-400"],
        ["Comprehensive Metabolic", "", "", ""],
        ["  Creatinine", "1.4 mg/dL", "1.2", "0.6-1.2"],
        ["  eGFR", "52 mL/min/1.73m²", "58", ">90"],
        ["  BUN", "28 mg/dL", "22", "7-20"],
        ["  Albumin", "3.2 g/dL", "3.5", "3.5-5.5"],
        ["Immunology", "", "", ""],
        ["  C3 Complement", "68 mg/dL", "72", "90-180"],
        ["  C4 Complement", "12 mg/dL", "14", "10-40"],
        ["  Anti-dsDNA", "145 IU/mL", "178", "<30"],
        ["  ESR", "42 mm/hr", "38", "<20"],
        ["  CRP", "8.5 mg/L", "6.2", "<10"],
        ["Urinalysis", "", "", ""],
        ["  Protein", "2+", "1+", "Negative"],
        ["  RBC", "5-10/hpf", "3-5", "0-2"],
        ["  24h Urine Protein", "1.8 g/day", "1.2", "<0.15"],
    ]

    lab_table = Table(lab_data, colWidths=[2.2*inch, 1.4*inch, 1.4*inch, 1.5*inch])
    lab_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d3748')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')]),
        ('FONTNAME', (0, 1), (0, 1), 'Helvetica-Bold'),
        ('FONTNAME', (0, 6), (0, 6), 'Helvetica-Bold'),
        ('FONTNAME', (0, 11), (0, 11), 'Helvetica-Bold'),
        ('FONTNAME', (0, 17), (0, 17), 'Helvetica-Bold'),
    ]))

    story.append(lab_table)
    story.append(Spacer(1, 0.2*inch))

    # Current Medications
    story.append(Paragraph("<b>CURRENT MEDICATIONS</b>", styles['Heading2']))

    med_data = [
        ["Medication", "Dose", "Frequency", "Indication"],
        ["Hydroxychloroquine", "400mg", "Daily", "SLE maintenance"],
        ["Mycophenolate Mofetil", "1000mg", "BID", "Lupus nephritis"],
        ["Prednisone", "10mg", "Daily AM", "SLE inflammation"],
        ["Warfarin", "5mg", "Daily PM", "APS anticoagulation"],
        ["Lisinopril", "10mg", "Daily", "Renal protection"],
        ["Calcium Carbonate", "1250mg", "TID with meals", "Bone protection"],
        ["Vitamin D3", "2000 IU", "Daily", "Bone health"],
        ["Omeprazole", "20mg", "Daily", "GI protection"],
    ]

    med_table = Table(med_data, colWidths=[2.2*inch, 1*inch, 1.2*inch, 2.1*inch])
    med_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2d3748')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f7fafc')]),
    ]))

    story.append(med_table)
    story.append(Spacer(1, 0.3*inch))
    story.append(PageBreak())

    # Assessment & Plan
    story.append(Paragraph("<b>ASSESSMENT & PLAN</b>", styles['Heading2']))

    assessment = """
    <b>1. Systemic Lupus Erythematosus (SLE) - Active Disease (SLEDAI score: 8)</b><br/>
    Assessment: Patient has active lupus with worsening renal involvement evidenced by
    increasing proteinuria (1.8 g/day from 1.2 g/day), rising creatinine (1.4 from 1.2),
    and declining eGFR (52 from 58). Serologic markers show mild improvement in anti-dsDNA
    antibodies but persistently low complement levels (C3, C4). Constitutional symptoms
    include fatigue and mild arthralgia.<br/><br/>

    <b>Plan:</b><br/>
    - Increase Mycophenolate Mofetil to 1500mg BID (higher target dose for active nephritis)<br/>
    - Continue Hydroxychloroquine 400mg daily (therapeutic blood level confirmed)<br/>
    - Prednisone: Increase to 20mg daily for 2 weeks, then taper by 2.5mg weekly back to 10mg<br/>
    - Repeat CMP, CBC, urinalysis, complement levels in 4 weeks<br/>
    - Consider Rituximab infusion if no improvement in proteinuria within 8 weeks<br/>
    - Nephrology consultation for consideration of repeat renal biopsy<br/><br/>

    <b>2. Lupus Nephritis Class IV - Worsening</b><br/>
    Assessment: Progression of nephritis based on laboratory parameters. 24-hour urine
    protein has increased 50% from last visit. Microscopic hematuria persists. eGFR decline
    suggests worsening glomerular function. Edema likely related to hypoalbuminemia and
    proteinuria (nephrotic range approaching).<br/><br/>

    <b>Plan:</b><br/>
    - Aggressive immunosuppression as above<br/>
    - Add Furosemide 20mg daily for edema management<br/>
    - Strict blood pressure control - target <120/80 mmHg<br/>
    - Dietary: Low sodium (<2g/day), moderate protein restriction (0.8g/kg/day)<br/>
    - Monitor for nephrotic syndrome development<br/>
    - Renal ultrasound to assess kidney size and rule out obstruction<br/><br/>

    <b>3. Antiphospholipid Syndrome (APS) - On Anticoagulation</b><br/>
    Assessment: Stable on Warfarin anticoagulation. Last INR 2.4 (target 2.0-3.0).
    No thrombotic events. Patient compliant with medication and monitoring.<br/><br/>

    <b>Plan:</b><br/>
    - Continue Warfarin 5mg daily<br/>
    - Recheck INR in 2 weeks (may need adjustment with prednisone increase)<br/>
    - Patient educated on bleeding precautions<br/>
    - Continue aspirin 81mg daily for additional antiplatelet effect<br/><br/>

    <b>4. Anemia of Chronic Disease vs. Anemia of CKD</b><br/>
    Assessment: Hemoglobin 11.2 g/dL, normocytic anemia. Likely multifactorial: chronic
    kidney disease, chronic inflammation from SLE, and possible Mycophenolate effect.<br/><br/>

    <b>Plan:</b><br/>
    - Check iron studies, ferritin, TIBC, reticulocyte count<br/>
    - Check Erythropoietin level<br/>
    - Consider Epoetin alfa if Epo level inappropriately low for degree of anemia<br/>
    - Supplement with oral iron if deficient<br/><br/>

    <b>5. Hypertension - Suboptimal Control</b><br/>
    Assessment: BP 132/84 mmHg, elevated from baseline. Critical to achieve tight BP
    control in setting of active nephritis.<br/><br/>

    <b>Plan:</b><br/>
    - Increase Lisinopril to 20mg daily (ACE inhibitor provides renal protection)<br/>
    - Add Amlodipine 5mg daily if BP not controlled in 2 weeks<br/>
    - Home BP monitoring: patient to log AM and PM readings<br/>
    - Reduce sodium intake<br/><br/>

    <b>6. Osteoporosis Risk - Glucocorticoid-Induced</b><br/>
    Assessment: Long-term prednisone use. Currently on calcium and vitamin D.<br/><br/>

    <b>Plan:</b><br/>
    - Continue Calcium Carbonate 1250mg TID and Vitamin D3 2000 IU daily<br/>
    - Order DEXA scan (baseline for future monitoring)<br/>
    - Consider bisphosphonate therapy if T-score indicates osteoporosis<br/><br/>

    <b>7. Health Maintenance</b><br/>
    - Annual ophthalmology exam for Hydroxychloroquine retinal toxicity screening<br/>
    - Influenza vaccine (inactive) - administered today<br/>
    - Pneumococcal vaccine due (immunosuppressed patient)<br/>
    - Annual lipid panel, fasting glucose (steroid-induced hyperglycemia risk)<br/>
    - Mammogram due (age-appropriate screening)
    """
    story.append(Paragraph(assessment, styles['Normal']))
    story.append(Spacer(1, 0.3*inch))

    # Follow-up
    story.append(Paragraph("<b>FOLLOW-UP</b>", styles['Heading2']))

    followup = """
    <b>Next Appointment:</b> 4 weeks (2026-02-19)<br/>
    <b>Labs Prior to Visit:</b> CBC, CMP, urinalysis, C3, C4, anti-dsDNA, INR<br/>
    <b>Patient Instructions:</b><br/>
    - Take increased medications as prescribed<br/>
    - Monitor blood pressure at home daily<br/>
    - Call immediately if: fever >38°C, severe headache, chest pain, leg swelling, unusual bruising/bleeding<br/>
    - Low sodium diet, moderate fluid intake<br/>
    - Avoid sun exposure, use SPF 50+ sunscreen daily<br/><br/>

    <b>Prescriptions Sent:</b><br/>
    1. Mycophenolate Mofetil 500mg tabs - Take 3 tabs BID<br/>
    2. Prednisone 5mg tabs - Take 4 tabs daily × 14 days, then taper<br/>
    3. Furosemide 20mg tabs - Take 1 tab daily<br/>
    4. Lisinopril 20mg tabs - Take 1 tab daily<br/><br/>

    <b>Time Spent:</b> 35 minutes (>50% counseling regarding disease management, medication changes, and prognosis)
    """
    story.append(Paragraph(followup, styles['Normal']))
    story.append(Spacer(1, 0.3*inch))

    # Signature
    sig = """
    <br/><br/>
    Electronically signed by:<br/>
    <b>Robert Williams, MD, FACP</b><br/>
    Internal Medicine & Rheumatology<br/>
    Date/Time: 2026-01-22 11:30 AM<br/>
    NPI: 1234567890
    """
    story.append(Paragraph(sig, ParagraphStyle('Signature', parent=styles['Normal'], fontSize=9)))

    doc.build(story)
    print(f"✓ Generated: {filename}")
    return filename


def generate_drug_discovery_report():
    """
    Pharma R&D Use Case: Drug discovery compound analysis
    Entities: Chemical, Protein, Genomic, Disease
    """
    filename = OUTPUT_DIR / "PHARMA_drug_discovery_compound_analysis.pdf"
    doc = SimpleDocTemplate(str(filename), pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#1a365d'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )

    story.append(Paragraph("COMPOUND ANALYSIS REPORT", title_style))
    story.append(Paragraph("Preclinical Development - Oncology Division", ParagraphStyle(
        'Subtitle', parent=styles['Normal'], fontSize=12, alignment=TA_CENTER, textColor=colors.HexColor('#2c5282')
    )))
    story.append(Spacer(1, 0.3*inch))

    # Compound Info
    header_data = [
        ["Compound ID:", "NTX-4782", "Project:", "KRAS G12C Inhibitor"],
        ["Class:", "Small Molecule", "Target:", "KRAS G12C Mutant Protein"],
        ["Report Date:", "2026-01-22", "Lead Scientist:", "Dr. Jennifer Park, PhD"],
    ]

    header_table = Table(header_data, colWidths=[1.3*inch, 2*inch, 1*inch, 2.2*inch])
    header_table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (2, 0), (2, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#ebf8ff')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#2c5282')),
    ]))

    story.append(header_table)
    story.append(Spacer(1, 0.3*inch))

    # Summary
    story.append(Paragraph("<b>EXECUTIVE SUMMARY</b>", styles['Heading2']))

    summary = """
    NTX-4782 is a novel covalent inhibitor targeting the KRAS G12C oncogenic mutation,
    which is present in approximately 13% of Non-Small Cell Lung Cancer (NSCLC), 3% of
    Colorectal Carcinoma, and 2% of Pancreatic Ductal Adenocarcinoma cases. The compound
    demonstrates potent in vitro activity against KRAS G12C-mutant cell lines with IC50
    values ranging from 2.5-8.7 nM. Selectivity studies show >1000-fold selectivity over
    wild-type KRAS and other RAS isoforms (NRAS, HRAS). Pharmacokinetic profiling indicates
    favorable oral bioavailability (48%) and extended half-life (6.2 hours in mice).
    NTX-4782 advances to IND-enabling toxicology studies.
    """
    story.append(Paragraph(summary, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # Molecular Target
    story.append(Paragraph("<b>MOLECULAR TARGET & MECHANISM OF ACTION</b>", styles['Heading2']))

    target = """
    <b>Target Protein:</b> KRAS (Kirsten Rat Sarcoma Viral Oncogene Homolog) G12C Mutant<br/>
    <b>Gene:</b> KRAS gene, chromosome 12p12.1<br/>
    <b>Mutation:</b> c.34G>T (p.Gly12Cys) - substitution of glycine to cysteine at codon 12<br/><br/>

    <b>Mechanism of Action:</b><br/>
    NTX-4782 is a covalent inhibitor that irreversibly binds to the cysteine 12 residue in
    the switch-II pocket of GDP-bound KRAS G12C. The compound contains an acrylamide warhead
    that forms a covalent bond with Cys12, locking KRAS in its inactive GDP-bound state.
    This prevents activation by guanine nucleotide exchange factors (GEFs) and blocks
    downstream signaling through RAF/MEK/ERK and PI3K/AKT pathways.<br/><br/>

    <b>Binding Affinity:</b><br/>
    - Kd (GDP-KRAS G12C): 0.8 nM (surface plasmon resonance)<br/>
    - Covalent modification: >95% at 1 hour (mass spectrometry)<br/>
    - Off-rate: Irreversible covalent binding
    """
    story.append(Paragraph(target, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # In Vitro Activity
    story.append(Paragraph("<b>IN VITRO CELLULAR ACTIVITY</b>", styles['Heading2']))

    invitro_data = [
        ["Cell Line", "Cancer Type", "KRAS Status", "IC50 (nM)", "GI50 (nM)"],
        ["NCI-H358", "NSCLC", "G12C", "2.5", "4.1"],
        ["NCI-H23", "NSCLC", "G12C", "3.8", "6.2"],
        ["SW1573", "NSCLC", "G12C", "5.2", "8.9"],
        ["SW837", "Colorectal", "G12C", "6.1", "10.3"],
        ["MIA PaCa-2", "Pancreatic", "G12C", "8.7", "14.2"],
        ["A549", "NSCLC", "Wild-type", ">10,000", ">10,000"],
        ["HCT116", "Colorectal", "G13D", ">10,000", ">10,000"],
        ["DLD-1", "Colorectal", "G13D", ">10,000", ">10,000"],
    ]

    invitro_table = Table(invitro_data, colWidths=[1.3*inch, 1.3*inch, 1.2*inch, 1.1*inch, 1.1*inch])
    invitro_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ebf8ff')]),
    ]))

    story.append(invitro_table)
    story.append(Spacer(1, 0.1*inch))

    invitro_notes = """
    <b>Notes:</b> IC50 = half-maximal inhibitory concentration (72h MTT assay).
    GI50 = growth inhibition 50% (colony formation assay). Compound demonstrates >1000-fold
    selectivity for KRAS G12C mutants over wild-type and other KRAS mutations.
    """
    story.append(Paragraph(invitro_notes, ParagraphStyle('Notes', parent=styles['Normal'], fontSize=8)))
    story.append(Spacer(1, 0.2*inch))

    # Pathway Analysis
    story.append(Paragraph("<b>SIGNALING PATHWAY INHIBITION</b>", styles['Heading2']))

    pathway = """
    Western blot analysis in NCI-H358 cells treated with NTX-4782 (100 nM, 24h) demonstrates
    dose-dependent inhibition of key signaling proteins:<br/><br/>

    <b>MAPK Pathway:</b><br/>
    - Phospho-ERK1/2 (Thr202/Tyr204): 92% reduction<br/>
    - Phospho-MEK1/2 (Ser217/221): 88% reduction<br/>
    - Total ERK1/2: No change (confirms on-target effect)<br/><br/>

    <b>PI3K/AKT Pathway:</b><br/>
    - Phospho-AKT (Ser473): 76% reduction<br/>
    - Phospho-S6 Ribosomal Protein (Ser235/236): 68% reduction<br/><br/>

    <b>Apoptosis Markers:</b><br/>
    - Cleaved PARP: 8.2-fold increase<br/>
    - Cleaved Caspase-3: 6.7-fold increase<br/>
    - Bcl-2: 45% reduction<br/><br/>

    <b>Cell Cycle Arrest:</b><br/>
    Flow cytometry analysis shows G1 phase arrest (65% G1 vs. 42% in control) with
    corresponding decrease in S phase (12% vs. 35%).
    """
    story.append(Paragraph(pathway, styles['Normal']))
    story.append(Spacer(1, 0.2*inch))

    # In Vivo Efficacy
    story.append(Paragraph("<b>IN VIVO EFFICACY - XENOGRAFT MODELS</b>", styles['Heading2']))

    invivo = """
    <b>Model:</b> NCI-H358 subcutaneous xenografts in athymic nude mice (n=10 per group)<br/>
    <b>Dosing Regimen:</b> NTX-4782 administered PO once daily × 21 days<br/><br/>

    <b>Results:</b>
    """
    story.append(Paragraph(invivo, styles['Normal']))

    invivo_data = [
        ["Dose (mg/kg)", "Tumor Growth\nInhibition (TGI)", "Tumor Regression", "Body Weight\nChange"],
        ["Vehicle", "—", "0/10 mice", "+2.1%"],
        ["10 mg/kg", "48%", "0/10 mice", "+1.8%"],
        ["30 mg/kg", "82%", "3/10 mice (30%)", "+0.9%"],
        ["100 mg/kg", "95%", "8/10 mice (80%)", "-1.2%"],
    ]

    invivo_table = Table(invivo_data, colWidths=[1.5*inch, 1.8*inch, 1.6*inch, 1.6*inch])
    invivo_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    story.append(invivo_table)
    story.append(Spacer(1, 0.1*inch))

    invivo_notes = """
    <b>Statistical Analysis:</b> 100 mg/kg dose achieved statistically significant tumor regression
    compared to vehicle control (p<0.001, two-way ANOVA). No treatment-related mortality observed.
    Minimal body weight loss at highest dose indicates acceptable tolerability.
    """
    story.append(Paragraph(invivo_notes, ParagraphStyle('Notes', parent=styles['Normal'], fontSize=8)))
    story.append(Spacer(1, 0.2*inch))

    # Pharmacokinetics
    story.append(Paragraph("<b>PHARMACOKINETICS (MOUSE, PO DOSING)</b>", styles['Heading2']))

    pk_data = [
        ["Parameter", "10 mg/kg", "30 mg/kg", "100 mg/kg"],
        ["Cmax (ng/mL)", "245", "892", "3,450"],
        ["Tmax (h)", "1.5", "2.0", "2.0"],
        ["AUC0-24h (ng·h/mL)", "1,680", "6,120", "24,800"],
        ["T½ (h)", "5.8", "6.2", "6.5"],
        ["Bioavailability (%)", "46", "48", "51"],
        ["Brain:Plasma Ratio", "0.18", "0.22", "0.25"],
    ]

    pk_table = Table(pk_data, colWidths=[2*inch, 1.5*inch, 1.5*inch, 1.5*inch])
    pk_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2c5282')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ebf8ff')]),
    ]))

    story.append(pk_table)
    story.append(Spacer(1, 0.2*inch))

    # Recommendation
    story.append(Paragraph("<b>RECOMMENDATION & NEXT STEPS</b>", styles['Heading2']))

    recommendation = """
    NTX-4782 demonstrates exceptional potency, selectivity, and in vivo efficacy against
    KRAS G12C-mutant tumors. The compound exhibits favorable pharmacokinetic properties with
    acceptable oral bioavailability and extended half-life supporting once-daily dosing.
    Safety profile in preliminary toxicology studies shows no major concerns.<br/><br/>

    <b>Recommended Actions:</b><br/>
    1. Initiate IND-enabling toxicology studies (28-day GLP tox in rats and dogs)<br/>
    2. Complete ADME profiling including metabolite identification and CYP450 interaction studies<br/>
    3. Conduct safety pharmacology studies (cardiovascular, respiratory, CNS)<br/>
    4. Scale-up synthesis to produce GMP material for Phase I clinical trial<br/>
    5. Develop biomarker strategy for patient selection (KRAS G12C mutation testing)<br/>
    6. Design Phase I dose-escalation study in advanced NSCLC patients<br/><br/>

    <b>Projected Timeline:</b><br/>
    - IND submission: Q3 2026<br/>
    - Phase I initiation: Q4 2026<br/>
    - First patient dosed: Q1 2027
    """
    story.append(Paragraph(recommendation, styles['Normal']))
    story.append(Spacer(1, 0.3*inch))

    # Footer
    footer = """
    <br/><br/>
    <b>Report Prepared By:</b> Dr. Jennifer Park, PhD - Senior Scientist, Oncology Discovery<br/>
    <b>Reviewed By:</b> Dr. Michael Thompson, PhD - VP, Preclinical Development<br/>
    <b>Date:</b> 2026-01-22<br/>
    <b>Classification:</b> CONFIDENTIAL - Internal Use Only
    """
    story.append(Paragraph(footer, ParagraphStyle('Footer', parent=styles['Normal'], fontSize=8)))

    doc.build(story)
    print(f"✓ Generated: {filename}")
    return filename


def main():
    """Generate all test documents."""
    print("=" * 60)
    print("GENERATING TEST DATA FOR CLIENT DEMOS")
    print("=" * 60)
    print()

    print("Target Industries:")
    print("1. CROs - Clinical trial data extraction")
    print("2. Pharma R&D - Pharmacovigilance, drug discovery")
    print("3. Medical Transcription - Entity tagging in notes")
    print()
    print(f"Output Directory: {OUTPUT_DIR.absolute()}")
    print("=" * 60)
    print()

    # Generate documents
    files_generated = []

    print("📄 Generating documents...")
    print()

    # CRO document
    print("[1/4] CRO Use Case: Clinical Trial Adverse Event Report")
    files_generated.append(generate_clinical_trial_report())

    # Pharma - Pharmacovigilance
    print("[2/4] Pharma R&D Use Case: Pharmacovigilance Safety Report")
    files_generated.append(generate_pharmacovigilance_report())

    # Medical Transcription
    print("[3/4] Medical Transcription Use Case: Clinical Progress Notes")
    files_generated.append(generate_medical_transcription())

    # Pharma - Drug Discovery
    print("[4/4] Pharma R&D Use Case: Drug Discovery Compound Analysis")
    files_generated.append(generate_drug_discovery_report())

    print()
    print("=" * 60)
    print("✅ ALL DOCUMENTS GENERATED SUCCESSFULLY!")
    print("=" * 60)
    print()
    print("Generated Files:")
    for i, file in enumerate(files_generated, 1):
        print(f"{i}. {file}")

    print()
    print("📊 Document Summary:")
    print()
    print("CRO_clinical_trial_adverse_events.pdf")
    print("  └─ Entities: Disease, Pharma, Anatomy, PII, Pathology")
    print("  └─ Use Case: Clinical trial safety monitoring, adverse event extraction")
    print()
    print("PHARMA_pharmacovigilance_drug_safety.pdf")
    print("  └─ Entities: Disease, Pharma, Anatomy, Pathology")
    print("  └─ Use Case: Drug safety surveillance, ICSR extraction")
    print()
    print("TRANSCRIPTION_clinical_progress_notes.pdf")
    print("  └─ Entities: Disease, Pharma, Anatomy, Pathology, Genomic, PII")
    print("  └─ Use Case: Medical transcription tagging, clinical note structuring")
    print()
    print("PHARMA_drug_discovery_compound_analysis.pdf")
    print("  └─ Entities: Chemical, Protein, Genomic, Disease")
    print("  └─ Use Case: Compound analysis, target identification, pathway extraction")
    print()
    print("=" * 60)
    print("Next Steps:")
    print("1. Upload these PDFs to the analyzer at http://localhost:3000/analyze")
    print("2. Test different models to showcase entity extraction")
    print("3. Use 'Enhanced Extraction' for scanned versions (Mistral OCR demo)")
    print("4. Export results as JSON/CSV for client review")
    print("=" * 60)


if __name__ == "__main__":
    main()
