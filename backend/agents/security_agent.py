from services.groq_service import call_llm
from services.scoring_service import calculate_risk_score
from typing import List, Dict, Any
import json
import time
import re

SYSTEM_PROMPT = """You are NeuroGuard's Security Agent — a senior application security engineer and ethical hacker.
You detect OWASP Top 10 vulnerabilities, hardcoded secrets, injection flaws, and insecure code patterns.
You apply: OWASP Top 10, CWE/SANS Top 25, NIST 800-53, CVE database patterns.
You detect: SQL injection, XSS, CSRF, path traversal, command injection, SSRF, insecure deserialization, hardcoded credentials.
Always respond in valid JSON format only."""

VULN_PATTERNS = {
    "SQL_Injection": [r"('|\"|;|--|OR\s+1=1|UNION\s+SELECT)", r"query\s*=\s*['\"].*\+"],
    "Hardcoded_Secret": [r"(api_key|secret|password|token)\s*=\s*['\"][^'\"]{8,}", r"sk-[a-zA-Z0-9]{20,}"],
    "Command_Injection": [r"os\.system\(", r"subprocess\.call\(.*shell=True"],
    "Path_Traversal": [r"\.\./\.\./", r"open\(.*\+.*\)"],
    "XSS": [r"innerHTML\s*=", r"document\.write\("]
}

async def run(files: List[Dict[str, Any]], plan: Dict) -> Dict[str, Any]:
    start = time.time()

    detected_vulns = {}
    code_files = []
    for f in files:
        content = f.get("preview", "")
        if f["extension"] in ["py", "js", "java", "ts", "php", "rb", "go"]:
            code_files.append(f)
            for vuln, patterns in VULN_PATTERNS.items():
                for pat in patterns:
                    if re.search(pat, content, re.IGNORECASE):
                        detected_vulns[vuln] = detected_vulns.get(vuln, 0) + 1

        if f["extension"] == "csv" and "vulnerability" in f["filename"].lower():
            try:
                import pandas as pd
                df = pd.read_csv(f["filepath"]) if f.get("filepath") else None
                if df is not None:
                    code_files.append({
                        "filename": f["filename"],
                        "extension": "csv",
                        "preview": df.to_string()[:1500],
                        "metadata": {"is_vuln_dataset": True}
                    })
            except Exception:
                pass

    file_info = [{
        "filename": f["filename"],
        "type": f["extension"],
        "preview": f.get("preview", "")[:800],
        "metadata": f.get("metadata", {})
    } for f in (code_files if code_files else files)]

    focus = plan.get("agent_assignments", {}).get("security_agent", "Scan for vulnerabilities")

    user_prompt = f"""
Perform comprehensive security vulnerability analysis:

FILES: {json.dumps(file_info, indent=2)}
STATIC-ANALYSIS DETECTIONS: {json.dumps(detected_vulns)}
FOCUS: {focus}

Analyze for:
1. OWASP Top 10 vulnerabilities
2. Hardcoded credentials/secrets
3. Injection flaws (SQL, Command, LDAP)
4. Insecure dependencies
5. Authentication/Authorization flaws
6. Cryptographic failures
7. Security misconfigurations
8. Vulnerable third-party components

Return JSON:
{{
  "findings": ["vuln 1 with severity", ...],
  "recommendations": ["specific fix 1", ...],
  "risk_score": <0-100>,
  "owasp_categories": ["A01:2021", ...],
  "cve_patterns": ["CVE-like patterns detected"],
  "critical_vulnerabilities": ["critical vuln 1"],
  "secure_coding_violations": ["violation 1"],
  "summary": "2-sentence security risk summary"
}}"""

    response = await call_llm(SYSTEM_PROMPT, user_prompt, temperature=0.15)
    elapsed = int((time.time() - start) * 1000)

    try:
        clean = response.strip()
        if "```" in clean:
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        result = json.loads(clean.strip())
    except Exception:
        score = min(100, 30 + len(detected_vulns) * 15)
        result = {
            "findings": [f"[CRITICAL] {k} pattern detected" for k in detected_vulns.keys()],
            "recommendations": ["Apply input sanitization", "Remove hardcoded secrets", "Use parameterized queries"],
            "risk_score": score,
            "owasp_categories": [],
            "critical_vulnerabilities": list(detected_vulns.keys()),
            "summary": "Static analysis detected security vulnerabilities requiring immediate attention."
        }

    return {
        "agent_name": "security_agent",
        "status": "completed",
        "risk_score": float(result.get("risk_score", 50.0)),
        "findings": result.get("findings", []),
        "recommendations": result.get("recommendations", []),
        "raw_analysis": json.dumps(result),
        "execution_time_ms": elapsed,
        "extra": {
            "static_detections": detected_vulns,
            "owasp_categories": result.get("owasp_categories", []),
            "critical_vulns": result.get("critical_vulnerabilities", [])
        }
    }
