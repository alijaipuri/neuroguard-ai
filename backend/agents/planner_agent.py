from services.groq_service import call_llm
from typing import List, Dict, Any
import json
import time

SYSTEM_PROMPT = """You are NeuroGuard's Planner Agent — the master orchestrator of an AI safety audit system.
Your role is to analyze uploaded assets (datasets, code, prompts, policy docs) and create a structured audit plan.
You think like a Chief AI Safety Officer with deep expertise in ML fairness, data privacy, cybersecurity, and AI governance.
Always respond in valid JSON format only."""

async def run(files: List[Dict[str, Any]], audit_types: List[str]) -> Dict[str, Any]:
    start = time.time()

    file_summary = []
    for f in files:
        file_summary.append({
            "name": f["filename"],
            "type": f["extension"],
            "size": f["size_bytes"],
            "preview": f["preview"][:500] if f.get("preview") else "",
            "metadata": f.get("metadata", {})
        })

    user_prompt = f"""
Analyze these uploaded files and create a comprehensive audit plan:

FILES: {json.dumps(file_summary, indent=2)}
REQUESTED AUDIT TYPES: {audit_types}

Return JSON with:
{{
  "audit_priority": "CRITICAL|HIGH|MEDIUM|LOW",
  "identified_risks": ["list of identified risk areas"],
  "agent_assignments": {{
    "bias_agent": "what to focus on",
    "privacy_agent": "what to focus on",
    "security_agent": "what to focus on",
    "compliance_agent": "what to focus on"
  }},
  "expected_findings": ["preliminary risk indicators found"],
  "audit_strategy": "overall audit approach in 2-3 sentences",
  "estimated_risk_level": "CRITICAL|HIGH|MEDIUM|LOW"
}}"""

    response = await call_llm(SYSTEM_PROMPT, user_prompt)
    elapsed = int((time.time() - start) * 1000)

    try:
        clean = response.strip()
        if clean.startswith("```"):
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        plan = json.loads(clean.strip())
    except Exception:
        plan = {
            "audit_priority": "HIGH",
            "identified_risks": ["Multiple risk factors detected"],
            "agent_assignments": {
                "bias_agent": "Analyze dataset for demographic disparities",
                "privacy_agent": "Scan for PII and data exposure",
                "security_agent": "Check code for vulnerabilities",
                "compliance_agent": "Verify regulatory compliance"
            },
            "expected_findings": ["Requires detailed analysis"],
            "audit_strategy": "Multi-agent parallel analysis with governor oversight",
            "estimated_risk_level": "HIGH"
        }

    return {
        "agent_name": "planner_agent",
        "status": "completed",
        "plan": plan,
        "execution_time_ms": elapsed
    }
