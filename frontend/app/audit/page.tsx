'use client';
import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import UploadZone from '../../components/UploadZone';
import HeatmapCard from '../../components/HeatmapCard';
import AgentDebate from '../../components/AgentDebate';
import RiskGauge from '../../components/RiskGauge';
import { auditApi, AuditResult } from '../../lib/api';
import { Play, Download, CheckCircle, XCircle, AlertTriangle, Loader2, Database } from 'lucide-react';

type Phase = 'setup' | 'running' | 'complete' | 'error';

const AGENT_STEPS = [
  'Planner Agent analyzing files...',
  'Bias Agent scanning for discrimination...',
  'Privacy Agent detecting PII...',
  'Security Agent checking vulnerabilities...',
  'Compliance Agent reviewing regulations...',
  'Multi-Agent Debate in progress...',
  'Ethical Governor rendering verdict...',
  'Generating executive report...',
];

export default function AuditPage() {
  const router = useRouter();
  const [projectName, setProjectName] = useState('');
  const [description, setDescription] = useState('');
  const [files, setFiles] = useState<File[]>([]);
  const [phase, setPhase] = useState<Phase>('setup');
  const [auditId, setAuditId] = useState('');
  const [result, setResult] = useState<AuditResult | null>(null);
  const [stepIdx, setStepIdx] = useState(0);
  const [datasets, setDatasets] = useState<any[]>([]);
  const [error, setError] = useState('');

  useEffect(() => {
    auditApi.getDatasets().then(setDatasets).catch(() => {});
  }, []);

  const pollStatus = async (id: string) => {
    let step = 0;
    const interval = setInterval(async () => {
      step = Math.min(step + 1, AGENT_STEPS.length - 1);
      setStepIdx(step);
      try {
        const status = await auditApi.getStatus(id);
        if (status.status === 'COMPLETED') {
          clearInterval(interval);
          const full = await auditApi.getResult(id);
          setResult(full);
          setPhase('complete');
        } else if (status.status === 'FAILED') {
          clearInterval(interval);
          setError('Audit failed — check your API keys and try again');
          setPhase('error');
        }
      } catch (e) {
        clearInterval(interval);
        setError('Connection error during audit');
        setPhase('error');
      }
    }, 5000);
  };

  const handleSubmit = async () => {
    if (!projectName.trim() || files.length === 0) {
      setError('Please enter a project name and upload at least one file');
      return;
    }
    setError('');
    setPhase('running');
    setStepIdx(0);

    const formData = new FormData();
    formData.append('project_name', projectName);
    formData.append('description', description);
    files.forEach(f => formData.append('files', f));

    try {
      const { audit_id } = await auditApi.runAudit(formData);
      setAuditId(audit_id);
      await pollStatus(audit_id);
    } catch (e: any) {
      setError(e?.response?.data?.detail || 'Failed to start audit');
      setPhase('error');
    }
  };

  if (phase === 'running') {
    return (
      <div className="max-w-2xl mx-auto px-6 py-16 flex flex-col items-center gap-8">
        <div className="relative">
          <div className="w-24 h-24 rounded-full border-2 border-indigo-500/30 flex items-center justify-center">
            <Loader2 className="w-10 h-10 text-indigo-400 animate-spin" />
          </div>
          <div className="absolute inset-0 rounded-full border-2 border-indigo-500/10 animate-ping" />
        </div>
        <div className="text-center space-y-2">
          <h2 className="font-display text-2xl font-bold text-white">Audit in Progress</h2>
          <p className="text-indigo-300 font-mono text-sm">{AGENT_STEPS[stepIdx]}</p>
          <p className="text-slate-500 text-xs font-mono">Audit ID: {auditId}</p>
        </div>
        <div className="w-full space-y-2">
          {AGENT_STEPS.map((s, i) => (
            <div key={i} className={`flex items-center gap-3 p-3 rounded-lg transition-all ${
              i < stepIdx ? 'opacity-50' : i === stepIdx ? 'bg-indigo-500/10 border border-indigo-500/30' : 'opacity-20'
            }`}>
              {i < stepIdx ? (
                <CheckCircle className="w-4 h-4 text-emerald-400" />
              ) : i === stepIdx ? (
                <Loader2 className="w-4 h-4 text-indigo-400 animate-spin" />
              ) : (
                <div className="w-4 h-4 rounded-full border border-slate-600" />
              )}
              <span className="text-sm text-slate-300 font-mono">{s}</span>
            </div>
          ))}
        </div>
        <p className="text-xs text-slate-600 font-mono">This typically takes 30-90 seconds</p>
      </div>
    );
  }

  if (phase === 'complete' && result) {
    const gov = result.governor_verdict;
    const deployColor = gov.deployment_recommendation === 'APPROVED' ? '#16a34a' : gov.deployment_recommendation === 'BLOCKED' ? '#dc2626' : '#d97706';

    return (
      <div className="max-w-6xl mx-auto px-6 py-8 space-y-6">
        <div className="flex items-center justify-between flex-wrap gap-4">
          <div>
            <h1 className="font-display text-3xl font-black text-white">{result.project_name}</h1>
            <p className="text-slate-400 font-mono text-sm">Audit #{result.audit_id} · {new Date(result.timestamp).toLocaleString()}</p>
          </div>
          <div className="flex items-center gap-3">
            <div className="px-4 py-2 rounded-xl border font-bold font-mono text-sm" style={{ color: deployColor, borderColor: `${deployColor}40`, backgroundColor: `${deployColor}10` }}>
              {gov.deployment_recommendation}
            </div>
            <button onClick={() => auditApi.downloadReport(result.audit_id)} className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 text-white px-4 py-2 rounded-xl text-sm font-medium transition-all">
              <Download className="w-4 h-4" /> PDF Report
            </button>
            <button onClick={() => setPhase('setup')} className="bg-white/5 hover:bg-white/10 text-slate-300 px-4 py-2 rounded-xl text-sm font-medium transition-all border border-white/10">
              New Audit
            </button>
          </div>
        </div>

        <div className="glass-card glow-border p-6">
          <h3 className="font-display font-bold text-lg text-white mb-3">Executive Summary</h3>
          <p className="text-slate-300 leading-relaxed">{result.executive_summary}</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="glass-card p-5 flex flex-col items-center gap-2">
            <RiskGauge score={result.heatmap.bias_risk} label="Bias" />
          </div>
          <div className="glass-card p-5 flex flex-col items-center gap-2">
            <RiskGauge score={result.heatmap.privacy_risk} label="Privacy" />
          </div>
          <div className="glass-card p-5 flex flex-col items-center gap-2">
            <RiskGauge score={result.heatmap.security_risk} label="Security" />
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <HeatmapCard heatmap={result.heatmap} />
          <div className="glass-card glow-border p-6 space-y-4">
            <h3 className="font-display font-bold text-lg text-white">Ethical Governor</h3>
            <div className="grid grid-cols-3 gap-3">
              {[
                { label: 'Fair', val: gov.is_fair },
                { label: 'Safe', val: gov.is_safe },
                { label: 'Private', val: gov.is_privacy_compliant },
              ].map(({ label, val }) => (
                <div key={label} className={`p-3 rounded-xl text-center border ${val ? 'border-emerald-500/30 bg-emerald-500/10' : 'border-red-500/30 bg-red-500/10'}`}>
                  {val ? <CheckCircle className="w-5 h-5 text-emerald-400 mx-auto mb-1" /> : <XCircle className="w-5 h-5 text-red-400 mx-auto mb-1" />}
                  <p className="text-xs font-mono text-slate-300">{label}</p>
                </div>
              ))}
            </div>
            <p className="text-sm text-slate-400">{gov.reasoning}</p>
            {gov.override_applied && (
              <div className="flex items-start gap-2 p-3 rounded-lg bg-red-500/10 border border-red-500/20">
                <AlertTriangle className="w-4 h-4 text-red-400 flex-shrink-0 mt-0.5" />
                <p className="text-xs text-red-300">Governor Override Applied</p>
              </div>
            )}
          </div>
        </div>

        {result.debate_transcript?.length > 0 && (
          <AgentDebate transcript={result.debate_transcript} synthesis={result.debate_synthesis} />
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="glass-card p-6 space-y-3">
            <h3 className="font-display font-bold text-white">Critical Findings</h3>
            {result.critical_findings.map((f, i) => (
              <div key={i} className="flex items-start gap-2 text-sm">
                <AlertTriangle className="w-4 h-4 text-red-400 flex-shrink-0 mt-0.5" />
                <span className="text-slate-300">{f}</span>
              </div>
            ))}
          </div>
          <div className="glass-card p-6 space-y-3">
            <h3 className="font-display font-bold text-white">Action Items</h3>
            {result.action_items.map((a, i) => (
              <div key={i} className="flex items-start gap-2 text-sm">
                <span className="text-indigo-400 font-mono">{i + 1}.</span>
                <span className="text-slate-300">{a}</span>
              </div>
            ))}
          </div>
        </div>

        {result.compliance_checklist && (
          <div className="glass-card p-6 space-y-4">
            <h3 className="font-display font-bold text-white">Compliance Checklist</h3>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
              {Object.entries(result.compliance_checklist).map(([key, val]) => (
                <div key={key} className={`p-3 rounded-xl text-center border ${val ? 'border-emerald-500/20 bg-emerald-500/5' : 'border-red-500/20 bg-red-500/5'}`}>
                  <p className={`text-xs font-mono ${val ? 'text-emerald-400' : 'text-red-400'}`}>{val ? '✓' : '✗'}</p>
                  <p className="text-xs text-slate-400 mt-1">{key.replace(/_/g, ' ')}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto px-6 py-10 space-y-8">
      <div>
        <h1 className="font-display text-4xl font-black text-white">New Audit</h1>
        <p className="text-slate-400 mt-2">Upload your AI assets and let NeuroGuard's agents analyze them.</p>
      </div>

      {error && (
        <div className="flex items-center gap-3 p-4 rounded-xl bg-red-500/10 border border-red-500/20 text-red-300 text-sm">
          <XCircle className="w-5 h-5 flex-shrink-0" />
          {error}
        </div>
      )}

      <div className="glass-card glow-border p-6 space-y-5">
        <div className="space-y-2">
          <label className="text-sm font-medium text-slate-300">Project Name *</label>
          <input
            value={projectName}
            onChange={e => setProjectName(e.target.value)}
            placeholder="e.g. Credit Scoring Model v2.1"
            className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-slate-200 placeholder-slate-600 focus:outline-none focus:border-indigo-500/50 transition-colors"
          />
        </div>
        <div className="space-y-2">
          <label className="text-sm font-medium text-slate-300">Description (optional)</label>
          <textarea
            value={description}
            onChange={e => setDescription(e.target.value)}
            placeholder="Brief description of the AI system being audited..."
            rows={2}
            className="w-full bg-white/5 border border-white/10 rounded-xl px-4 py-3 text-slate-200 placeholder-slate-600 focus:outline-none focus:border-indigo-500/50 transition-colors resize-none"
          />
        </div>

        <div className="space-y-2">
          <label className="text-sm font-medium text-slate-300">Upload Files *</label>
          <UploadZone onFilesChange={setFiles} />
        </div>

        {datasets.length > 0 && (
          <div className="p-4 rounded-xl bg-indigo-500/5 border border-indigo-500/20 space-y-2">
            <div className="flex items-center gap-2">
              <Database className="w-4 h-4 text-indigo-400" />
              <span className="text-sm font-medium text-indigo-300">Preloaded Datasets Available</span>
            </div>
            <p className="text-xs text-slate-500">The following datasets are preloaded in the system and will be referenced in bias, privacy, and security analysis:</p>
            <div className="flex gap-2 flex-wrap">
              {datasets.map((d: any) => (
                <span key={d.filename} className="text-xs font-mono bg-indigo-500/10 text-indigo-400 border border-indigo-500/20 px-2 py-1 rounded">
                  {d.filename}
                </span>
              ))}
            </div>
          </div>
        )}

        <button
          onClick={handleSubmit}
          disabled={!projectName.trim() || files.length === 0}
          className="w-full flex items-center justify-center gap-3 bg-indigo-600 hover:bg-indigo-500 disabled:bg-slate-700 disabled:cursor-not-allowed text-white px-6 py-4 rounded-xl font-bold text-lg transition-all hover:shadow-lg hover:shadow-indigo-500/30"
        >
          <Play className="w-5 h-5" />
          Launch Audit
        </button>
      </div>
    </div>
  );
}
