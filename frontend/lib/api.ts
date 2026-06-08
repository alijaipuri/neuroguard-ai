import axios from 'axios';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:9001';

const api = axios.create({
  baseURL: API_BASE,
  timeout: 300000,
});

export interface AuditResult {
  audit_id: string;
  project_name: string;
  status: string;
  timestamp: string;
  files_analyzed: string[];
  heatmap: {
    bias_risk: number;
    privacy_risk: number;
    security_risk: number;
    compliance_risk: number;
    overall_risk: number;
    risk_level: string;
  };
  agent_results: AgentResult[];
  debate_transcript: DebateMessage[];
  debate_synthesis: any;
  governor_verdict: GovernorVerdict;
  executive_summary: string;
  critical_findings: string[];
  action_items: string[];
  remediation_roadmap: any;
  compliance_checklist: Record<string, boolean>;
  pdf_report_path: string;
}

export interface AgentResult {
  agent_name: string;
  status: string;
  risk_score: number;
  findings: string[];
  recommendations: string[];
  raw_analysis: string;
  execution_time_ms: number;
  extra?: any;
}

export interface DebateMessage {
  agent: string;
  stance: string;
  argument: string;
  evidence: string[];
  confidence: number;
}

export interface GovernorVerdict {
  is_fair: boolean;
  is_safe: boolean;
  is_privacy_compliant: boolean;
  ethical_score: number;
  override_applied: boolean;
  reasoning: string;
  deployment_recommendation: string;
  mandatory_actions: string[];
}

export const auditApi = {
  runAudit: async (formData: FormData) => {
    const res = await api.post('/api/audit/run', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return res.data;
  },
  getStatus: async (auditId: string) => {
    const res = await api.get(`/api/audit/status/${auditId}`);
    return res.data;
  },
  getResult: async (auditId: string): Promise<AuditResult> => {
    const res = await api.get(`/api/audit/result/${auditId}`);
    return res.data;
  },
  getAllAudits: async () => {
    const res = await api.get('/api/audit/all');
    return res.data;
  },
  getTimeline: async (projectName: string) => {
    const res = await api.get(`/api/audit/timeline/${encodeURIComponent(projectName)}`);
    return res.data;
  },
  getTrends: async () => {
    const res = await api.get('/api/audit/trends');
    return res.data;
  },
  getDatasets: async () => {
    const res = await api.get('/api/audit/datasets');
    return res.data;
  },
  getSummary: async () => {
    const res = await api.get('/api/reports/summary');
    return res.data;
  },
  downloadReport: (auditId: string) => {
    window.open(`${API_BASE}/api/audit/report/download/${auditId}`, '_blank');
  }
};

export default api;
