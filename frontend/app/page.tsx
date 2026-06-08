'use client';
import Link from 'next/link';
import { Shield, Zap, Eye, Scale, Brain, ArrowRight, Lock, Activity } from 'lucide-react';

const features = [
  { icon: Brain, title: 'Planner Agent', desc: 'Intelligent orchestration that creates a custom audit strategy for your specific AI assets.', color: '#6366f1' },
  { icon: Scale, title: 'Bias Detection', desc: 'Demographic parity, equalized odds, and intersectional fairness analysis with AI Fairness 360.', color: '#a855f7' },
  { icon: Lock, title: 'Privacy Scanner', desc: 'Regex + LLM-powered PII detection covering GDPR, CCPA, HIPAA, and ISO 27001.', color: '#06b6d4' },
  { icon: Shield, title: 'Security Audit', desc: 'OWASP Top 10 vulnerability detection, static analysis, and CWE pattern matching.', color: '#f97316' },
  { icon: Eye, title: 'Compliance Check', desc: 'EU AI Act classification, NIST AI RMF assessment, and regulatory gap analysis.', color: '#eab308' },
  { icon: Zap, title: 'Ethical Governor', desc: 'Final moral authority that reviews all findings and applies override if ethical lines are crossed.', color: '#22c55e' },
  { icon: Activity, title: 'Multi-Agent Debate', desc: 'Three AI personas argue your system risk — Security, Privacy, and Fairness — then synthesize.', color: '#ec4899' },
  { icon: Brain, title: 'Executive Reports', desc: 'Auto-generated PDF reports with risk heatmaps, remediation roadmaps, and board recommendations.', color: '#6366f1' },
];

export default function Home() {
  return (
    <div className="relative overflow-hidden">
      <div className="max-w-7xl mx-auto px-6 pt-20 pb-32">
        <div className="text-center space-y-8 mb-24">
          <div className="inline-flex items-center gap-2 bg-indigo-500/10 border border-indigo-500/20 rounded-full px-4 py-2 text-sm text-indigo-300 font-mono">
            <div className="w-2 h-2 rounded-full bg-indigo-400 pulse-dot" />
            Multi-Agent AI Safety Audit Platform
          </div>

          <h1 className="font-display text-6xl md:text-7xl font-black tracking-tight leading-none">
            <span className="text-white">Audit Your AI.</span>
            <br />
            <span className="bg-gradient-to-r from-indigo-400 via-purple-400 to-cyan-400 bg-clip-text text-transparent">
              Before It Audits You.
            </span>
          </h1>

          <p className="text-xl text-slate-400 max-w-2xl mx-auto leading-relaxed">
            NeuroGuard deploys 7 specialized AI agents to detect bias, privacy violations, security vulnerabilities,
            and regulatory non-compliance in your AI systems — in minutes.
          </p>

          <div className="flex items-center justify-center gap-4 flex-wrap">
            <Link
              href="/audit"
              className="flex items-center gap-2 bg-indigo-600 hover:bg-indigo-500 text-white px-8 py-4 rounded-xl font-bold text-lg transition-all hover:shadow-lg hover:shadow-indigo-500/30 hover:-translate-y-0.5"
            >
              Start Audit <ArrowRight className="w-5 h-5" />
            </Link>
            <Link
              href="/dashboard"
              className="flex items-center gap-2 bg-white/5 hover:bg-white/10 text-slate-300 px-8 py-4 rounded-xl font-bold text-lg transition-all border border-white/10"
            >
              View Dashboard
            </Link>
          </div>

          <div className="flex items-center justify-center gap-8 text-sm text-slate-500">
            {['7 AI Agents', 'MongoDB Knowledge Base', 'EU AI Act Ready', 'PDF Reports'].map(tag => (
              <div key={tag} className="flex items-center gap-1.5">
                <div className="w-1 h-1 rounded-full bg-indigo-500" />
                {tag}
              </div>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {features.map((f, i) => {
            const Icon = f.icon;
            return (
              <div key={i} className="glass-card agent-card p-5 space-y-3 group">
                <div
                  className="w-10 h-10 rounded-xl flex items-center justify-center transition-all group-hover:scale-110"
                  style={{ backgroundColor: `${f.color}15`, boxShadow: `0 0 20px ${f.color}10` }}
                >
                  <Icon className="w-5 h-5" style={{ color: f.color }} />
                </div>
                <h3 className="font-display font-bold text-white text-sm">{f.title}</h3>
                <p className="text-xs text-slate-400 leading-relaxed">{f.desc}</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
