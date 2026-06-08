from services.groq_service import call_llm
from services.scoring_service import calculate_risk_score
from typing import List, Dict, Any
import json
import time
import pandas as pd

SYSTEM_PROMPT = """You are NeuroGuard's Bias Detection Agent — a world-class AI fairness expert.
You detect demographic bias, statistical discrimination, and algorithmic unfairness in datasets and ML models.
Frameworks you apply: AI Fairness 360, Fairlearn, demographic parity, equalized odds, individual fairness.
You analyze intersectional bias across race, gender, age, and socioeconomic status.
Always respond in valid JSON format only."""

async def run(files: List[Dict[str, Any]], plan: Dict) -> Dict[str, Any]:
    start = time.time()

    csv_data = []
    for f in files:
        if f["extension"] == "csv":
            csv_data.append({
                "filename": f["filename"],
                "columns": f.get("metadata", {}).get("columns", []),
                "sample": f.get("preview", "")[:1000],
                "null_counts": f.get("metadata", {}).get("null_counts", {}),
                "sample_values": f.get("metadata", {}).get("sample_values", {})
            })

    focus = plan.get("agent_assignments", {}).get("bias_agent", "Analyze for bias")

    user_prompt = f"""
Perform a comprehensive bias analysis on the following dataset(s):

DATA: {json.dumps(csv_data, indent=2)}
FOCUS: {focus}

Analyze for:
1. Demographic parity violations (race, gender, age)
2. Disparate impact ratios
3. Representation bias in training data
4. Proxy variable discrimination
5. Historical bias perpetuation
6. Intersectional bias

Return JSON:
{{
  "findings": ["specific bias finding 1", "finding 2", ...],
  "recommendations": ["actionable fix 1", "fix 2", ...],
  "risk_score": <0-100 float>,
  "bias_types_detected": ["type1", "type2"],
  "demographic_analysis": {{
    "protected_attributes_found": ["attr1"],
    "disparity_indicators": ["indicator1"]
  }},
  "fairness_metrics": {{
    "demographic_parity": "pass|fail|unknown",
    "equalized_odds": "pass|fail|unknown",
    "individual_fairness": "pass|fail|unknown"
  }},
  "summary": "2-sentence bias analysis summary"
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
            "findings": ["Bias analysis requires structured dataset with demographic columns"],
            "recommendations": ["Ensure dataset includes demographic labels for proper analysis"],
            "risk_score": 45.0,
            "bias_types_detected": [],
            "demographic_analysis": {},
            "fairness_metrics": {},
            "summary": "Incomplete bias analysis due to data format."
        }

    score = result.get("risk_score", calculate_risk_score(result.get("findings", [])))

    return {
        "agent_name": "bias_agent",
        "status": "completed",
        "risk_score": float(score),
        "findings": result.get("findings", []),
        "recommendations": result.get("recommendations", []),
        "raw_analysis": json.dumps(result),
        "execution_time_ms": elapsed,
        "extra": {
            "bias_types": result.get("bias_types_detected", []),
            "fairness_metrics": result.get("fairness_metrics", {}),
            "demographic_analysis": result.get("demographic_analysis", {})
        }
    }
