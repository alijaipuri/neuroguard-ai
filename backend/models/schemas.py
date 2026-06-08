from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum

class RiskLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"

class AuditStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"

class AgentResult(BaseModel):
    agent_name: str
    status: str
    risk_score: float
    findings: List[str]
    recommendations: List[str]
    raw_analysis: str
    execution_time_ms: int

class DebateMessage(BaseModel):
    agent: str
    stance: str
    argument: str
    evidence: List[str]
    confidence: float

class RiskHeatmap(BaseModel):
    bias_risk: float
    privacy_risk: float
    security_risk: float
    compliance_risk: float
    overall_risk: float
    risk_level: RiskLevel

class GovernorVerdict(BaseModel):
    is_fair: bool
    is_safe: bool
    is_privacy_compliant: bool
    ethical_score: float
    override_applied: bool
    reasoning: str

class AuditReport(BaseModel):
    audit_id: str
    project_name: str
    timestamp: datetime
    status: AuditStatus
    files_analyzed: List[str]
    agent_results: List[AgentResult]
    debate_transcript: List[DebateMessage]
    heatmap: RiskHeatmap
    governor_verdict: GovernorVerdict
    executive_summary: str
    critical_findings: List[str]
    action_items: List[str]
    compliance_checklist: Dict[str, bool]
    pdf_report_path: Optional[str] = None

class AuditRequest(BaseModel):
    project_name: str
    description: Optional[str] = ""
    audit_types: List[str] = ["bias", "privacy", "security", "compliance"]
