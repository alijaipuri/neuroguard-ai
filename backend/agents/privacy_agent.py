from services.groq_service import call_llm
from services.scoring_service import calculate_risk_score
from typing import List, Dict, Any
import json
import time
import re

SYSTEM_PROMPT = """You are NeuroGuard's Privacy Agent — a data protection and GDPR/CCPA/HIPAA compliance expert.
You detect PII exposure, data privacy violations, consent framework gaps, and regulatory non-compliance.
You apply: GDPR Article 9, CCPA, HIPAA Safe Harbor, ISO 27001, NIST Privacy Framework.
You identify: SSNs, credit cards, health data, biometrics, location data, and derived sensitive attributes.
Always respond in valid JSON format only."""

PII_PATTERNS = {
    "SSN": r'\b\d{3}-\d{2}-\d{4}\b',
    "Credit Card": r'\b(?:\d{4}[-\s]?){3}\d{4}\b',
    "Email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
    "Phone": r'\b(?:\+?1[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}\b',
    "IP Address": r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
    "DOB": r'\b\d{4}-\d{2}-\d{2}\b'
}

async def run(files: List[Dict[str, Any]], plan: Dict) -> Dict[str, Any]:
    start = time.time()

    detected_pii = {}
    for f in files:
        preview = f.get("preview", "") + str(f.get("metadata", {}).get("sample_values", {}))
        for pii_type, pattern in PII_PATTERNS.items():
            matches = re.findall(pattern, preview)
            if matches:
                detected_pii[pii_type] = len(matches)

    file_info = [{
        "filename": f["filename"],
        "type": f["extension"],
        "columns": f.get("metadata", {}).get("columns", []),
        "preview": f.get("preview", "")[:800]
    } for f in files]

    focus = plan.get("agent_assignments", {}).get("privacy_agent", "Scan for PII")

    user_prompt = f"""
Perform comprehensive privacy and PII analysis:

FILES: {json.dumps(file_info, indent=2)}
REGEX-DETECTED PII: {json.dumps(detected_pii)}
FOCUS: {focus}

Analyze for:
1. Direct PII (SSN, email, phone, credit card, DOB)
2. Quasi-identifiers (age+zip+gender combinations)
3. Sensitive categories (health, financial, biometric)
4. Data minimization violations
5. GDPR/CCPA/HIPAA compliance gaps
6. Consent and retention policy issues
7. De-identification adequacy

Return JSON:
{{
  "findings": ["finding 1", "finding 2", ...],
  "recommendations": ["fix 1", "fix 2", ...],
  "risk_score": <0-100>,
  "pii_categories_found": ["category1"],
  "regulatory_violations": ["GDPR Art.9", ...],
  "data_subject_rights_gaps": ["gap1"],
  "anonymization_assessment": "adequate|inadequate|partial",
  "summary": "2-sentence privacy risk summary"
}}"""

    response = await call_llm(SYSTEM_PROMPT, user_prompt, temperature=0.2)
    elapsed = int((time.time() - start) * 1000)

    try:
        clean = response.strip()
        if "```" in clean:
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        result = json.loads(clean.strip())
    except Exception:
        score = min(100, 40 + len(detected_pii) * 10)
        result = {
            "findings": [f"Detected {k}: {v} instances" for k, v in detected_pii.items()],
            "recommendations": ["Apply data masking", "Review retention policies"],
            "risk_score": score,
            "pii_categories_found": list(detected_pii.keys()),
            "regulatory_violations": [],
            "summary": "PII exposure detected requiring immediate remediation."
        }

    if detected_pii:
        for pii_type in detected_pii:
            finding = f"Direct PII detected: {pii_type}"
            if finding not in result.get("findings", []):
                result.setdefault("findings", []).append(finding)

    return {
        "agent_name": "privacy_agent",
        "status": "completed",
        "risk_score": float(result.get("risk_score", 50.0)),
        "findings": result.get("findings", []),
        "recommendations": result.get("recommendations", []),
        "raw_analysis": json.dumps(result),
        "execution_time_ms": elapsed,
        "extra": {
            "regex_detected_pii": detected_pii,
            "regulatory_violations": result.get("regulatory_violations", []),
            "anonymization": result.get("anonymization_assessment", "unknown")
        }
    }
