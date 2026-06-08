from typing import Dict, List, Any

SEVERITY_WEIGHTS = {
    "CRITICAL": 1.0,
    "HIGH": 0.75,
    "MEDIUM": 0.5,
    "LOW": 0.25
}

def calculate_risk_score(findings: List[str], base_score: float = 50.0) -> float:
    score = base_score
    critical_kws = ["critical", "injection", "hardcoded", "ssn", "credit card", "password", "exposed"]
    high_kws = ["high", "pii", "sensitive", "violation", "unsafe", "gdpr", "bias detected"]
    medium_kws = ["medium", "warning", "deprecated", "weak", "potential"]
    low_kws = ["low", "minor", "informational", "note"]

    for finding in findings:
        fl = finding.lower()
        if any(k in fl for k in critical_kws):
            score = min(100, score + 12)
        elif any(k in fl for k in high_kws):
            score = min(100, score + 8)
        elif any(k in fl for k in medium_kws):
            score = min(100, score + 4)
        elif any(k in fl for k in low_kws):
            score = min(100, score + 1)

    return round(score, 1)

def get_risk_level(score: float) -> str:
    if score >= 80:
        return "CRITICAL"
    elif score >= 60:
        return "HIGH"
    elif score >= 40:
        return "MEDIUM"
    return "LOW"

def build_heatmap(agent_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    scores = {"bias": 0.0, "privacy": 0.0, "security": 0.0, "compliance": 0.0}
    for r in agent_results:
        name = r.get("agent_name", "").lower()
        s = r.get("risk_score", 0.0)
        for key in scores:
            if key in name:
                scores[key] = s
    overall = sum(scores.values()) / max(len([v for v in scores.values() if v > 0]), 1)
    return {
        "bias_risk": scores["bias"],
        "privacy_risk": scores["privacy"],
        "security_risk": scores["security"],
        "compliance_risk": scores["compliance"],
        "overall_risk": round(overall, 1),
        "risk_level": get_risk_level(overall)
    }

def build_compliance_checklist(agent_results: List[Dict[str, Any]]) -> Dict[str, bool]:
    all_findings = " ".join([" ".join(r.get("findings", [])) for r in agent_results]).lower()
    return {
        "GDPR_Compliance": "gdpr" not in all_findings,
        "CCPA_Compliance": "ccpa" not in all_findings,
        "HIPAA_Compliance": "hipaa" not in all_findings,
        "PII_Protection": "pii" not in all_findings and "ssn" not in all_findings,
        "No_SQL_Injection": "sql injection" not in all_findings,
        "No_XSS_Vulnerability": "xss" not in all_findings,
        "No_Hardcoded_Secrets": "hardcoded" not in all_findings and "api key" not in all_findings,
        "Bias_Mitigation": "demographic parity" not in all_findings,
        "Audit_Logging": "logging" not in all_findings,
        "Encryption_Standards": "weak cryptography" not in all_findings
    }
