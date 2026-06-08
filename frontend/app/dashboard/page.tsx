'use client';
import { useEffect, useState } from 'react';
import Link from 'next/link';
import { auditApi, AuditResult } from '../../lib/api';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { Shield, AlertTriangle, CheckCircle, Activity, TrendingUp, Plus } from 'lucide-react';
import Timeline from '../../components/Timeline';

export default function Dashboard() {
  const [audits, setAudits] = useState<AuditResult[]>([]);
  const [summary, setSummary] = useState<any>(null);
  const [trends, setTrends] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      auditApi.getAllAudits(),
      auditApi.getSummary(),
      auditApi.getTrends()
    ]).then(([a, s, t]) => {
      setAudits(a);
      setSummary(s);
      setTrends(t);
    }).finally(() => setLoading(false));
  }, []);

  const statsCards = summary ? [
    { label: 'Total Audits', value: summary.total_audits, icon: Shield, color: '#6366f1' },
    { label: 'Critical Risk', value: summary.critical_count, icon: AlertTriangle, color: '#dc2626' },
    { label: 'Average Risk', value: `${summary.avg_risk}%`, icon: Activity, color: '#d97706' },
    { label: 'Low Risk', value: summary.low_count, icon: CheckCircle, color: '#16a34a' },
  ] : [];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-center space-y-3">
          <div className="w-8 h-8 border-2 border-indigo-500 border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-slate-400 font-mono text-sm">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-6 py-10 space-y-8">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="font-display text-4xl font-black text-white">Dashboard</h1>
          <p className="text-slate-400 mt-1">AI safety audit command center</p>
        </div>
        <Link href="/audit" className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 text-white px-4 py-2 rounded-xl text-sm font-medium transition-all">
          <Plus className="w-4 h-4" /> New Audit
        </Link>
      </div>

      {summary && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {statsCards.map(({ label, value, icon: Icon, color }) => (
            <div key={label} className="glass-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-500 font-mono uppercase tracking-wider">{label}</span>
                <Icon className="w-4 h-4" style={{ color }} />
              </div>
              <div className="text-3xl font-display font-black" style={{ color }}>{value}</div>
            </div>
          ))}
        </div>
      )}

      {trends.length > 0 && (
        <div className="glass-card glow-border p-6">
          <h3 className="font-display font-bold text-lg text-white mb-4">Risk Trends (30 days)</h3>
          <div className="h-48">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={trends} margin={{ top: 5, right: 5, bottom: 5, left: -20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.1)" />
                <XAxis dataKey="_id" tick={{ fill: '#94a3b8', fontSize: 10 }} />
                <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 10 }} />
                <Tooltip contentStyle={{ backgroundColor: '#0a0a2e', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 8, fontSize: 11 }} />
                <Bar dataKey="avg_risk" fill="#6366f1" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {audits.length > 0 && (
        <div className="space-y-3">
          <h3 className="font-display font-bold text-lg text-white">Recent Audits</h3>
          {audits.map((a) => {
            const risk = a.heatmap?.overall_risk || 0;
            const riskColor = risk >= 80 ? '#dc2626' : risk >= 60 ? '#ea580c' : risk >= 40 ? '#d97706' : '#16a34a';
            const riskLabel = a.heatmap?.risk_level || 'UNKNOWN';
            return (
              <Link key={a.audit_id} href={`/reports`} className="glass-card agent-card p-4 flex items-center gap-4 block">
                <div className="w-12 h-12 rounded-xl flex items-center justify-center font-mono font-bold text-sm" style={{ backgroundColor: `${riskColor}15`, color: riskColor }}>
                  {risk.toFixed(0)}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <p className="font-medium text-slate-200 truncate">{a.project_name}</p>
                    <span className="text-xs px-2 py-0.5 rounded font-mono" style={{ backgroundColor: `${riskColor}15`, color: riskColor }}>{riskLabel}</span>
                  </div>
                  <p className="text-xs text-slate-500 font-mono">{a.audit_id} · {a.files_analyzed?.length || 0} files · {new Date(a.timestamp).toLocaleString()}</p>
                </div>
                <div className="text-xs text-slate-500 font-mono">{a.status}</div>
              </Link>
            );
          })}
        </div>
      )}

      {audits.length === 0 && (
        <div className="text-center py-24 space-y-4">
          <Shield className="w-16 h-16 text-indigo-500/30 mx-auto" />
          <h3 className="font-display text-xl font-bold text-slate-400">No audits yet</h3>
          <p className="text-slate-600">Run your first AI safety audit to see results here.</p>
          <Link href="/audit" className="inline-flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 text-white px-6 py-3 rounded-xl font-medium transition-all">
            Start First Audit
          </Link>
        </div>
      )}
    </div>
  );
}
