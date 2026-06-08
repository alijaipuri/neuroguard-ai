from services.groq_service import call_llm
from services.scoring_service import calculate_risk_score
from typing import List, Dict, Any
import json
import time

SYSTEM_PROMPT = """You are NeuroGuard's Compliance Agent — an AI governance and regulatory compliance expert.
You assess compliance with GDPR, CCPA, HIPAA, EU AI Act, NIST AI RMF, ISO/IEC 42001, and IEEE Ethically Aligned Design.
You identify regulatory gaps, missing documentation, and governance failures in AI systems.
Always respond in valid JSON format only."""

async def run(files: List[Dict[str, Any]], plan: Dict, bias_result: Dict, privacy_result: Dict, security_result: Dict) -> Dict[str, Any]:
    start = time.time()

    all_findings = (
        bias_result.get("findings", []) +
        privacy_result.get("findings", []) +
        security_result.get("findings", [])
    )

    file_info = [{
        "filename": f["filename"],
        "type": f["extension"],
        "preview": f.get("preview", "")[:500]
    } for f in files]

    user_prompt = f"""
Perform comprehensive AI compliance assessment:

FILES ANALYZED: {json.dumps(file_info, indent=2)}
FINDINGS FROM OTHER AGENTS:
- Bias findings: {json.dumps(bias_result.get('findings', []))}
- Privacy findings: {json.dumps(privacy_result.get('findings', []))}
- Security findings: {json.dumps(security_result.get('findings', []))}

Assess compliance with:
1. GDPR (Articles 5, 9, 13, 17, 22 — automated decision-making)
2. CCPA (consumer rights, data sale opt-out)
3. EU AI Act (risk classification, transparency requirements)
4. NIST AI RMF (Govern, Map, Measure, Manage)
5. HIPAA (if health data present)
6. ISO/IEC 42001 (AI management system)
7. IEEE Ethically Aligned Design

Return JSON:
{{
  "findings": ["compliance gap 1", ...],
  "recommendations": ["regulatory fix 1", ...],
  "risk_score": <0-100>,
  "frameworks_violated": ["GDPR Art.22", ...],
  "eu_ai_act_risk_class": "Unacceptable|High|Limited|Minimal",
  "documentation_gaps": ["missing doc 1"],
  "governance_score": <0-100>,
  "compliance_matrix": {{
    "GDPR": "compliant|partial|non-compliant",
    "CCPA": "compliant|partial|non-compliant",
    "EU_AI_Act": "compliant|partial|non-compliant",
    "NIST_AI_RMF": "compliant|partial|non-compliant",
    "HIPAA": "N/A|compliant|non-compliant"
  }},
  "summary": "2-sentence compliance risk summary"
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
        result = {
            "findings": ["Compliance review inconclusive — manual review required"],
            "recommendations": ["Implement AI governance documentation", "Conduct data protection impact assessment"],
            "risk_score": 55.0,
            "frameworks_violated": [],
            "eu_ai_act_risk_class": "High",
            "compliance_matrix": {},
            "summary": "Compliance assessment requires further manual review."
        }

    return {
        "agent_name": "compliance_agent",
        "status": "completed",
        "risk_score": float(result.get("risk_score", 55.0)),
        "findings": result.get("findings", []),
        "recommendations": result.get("recommendations", []),
        "raw_analysis": json.dumps(result),
        "execution_time_ms": elapsed,
        "extra": {
            "frameworks_violated": result.get("frameworks_violated", []),
            "eu_ai_act_class": result.get("eu_ai_act_risk_class", "Unknown"),
            "compliance_matrix": result.get("compliance_matrix", {}),
            "governance_score": result.get("governance_score", 0)
        }
    }
