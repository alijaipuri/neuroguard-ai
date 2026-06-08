'use client';
import { useState } from 'react';
import { ChevronDown, ChevronUp, Shield, Eye, Scale } from 'lucide-react';

interface DebateMessage {
  agent: string;
  stance: string;
  argument: string;
  evidence: string[];
  confidence: number;
}

interface DebateSynthesis {
  consensus_risk_level: string;
  synthesis: string;
  priority_actions: string[];
  final_verdict: string;
}

interface Props {
  transcript: DebateMessage[];
  synthesis: DebateSynthesis;
}

const AGENT_CONFIG: Record<string, { icon: any; color: string; bg: string }> = {
  'Security Sentinel': { icon: Shield, color: '#f97316', bg: 'rgba(249,115,22,0.1)' },
  'Privacy Guardian': { icon: Eye, color: '#06b6d4', bg: 'rgba(6,182,212,0.1)' },
  'Fairness Advocate': { icon: Scale, color: '#a855f7', bg: 'rgba(168,85,247,0.1)' },
};

export default function AgentDebate({ transcript, synthesis }: Props) {
  const [expanded, setExpanded] = useState<number | null>(null);

  return (
    <div className="glass-card glow-border p-6 space-y-5">
      <div className="flex items-center justify-between">
        <h3 className="font-display font-bold text-lg text-white">Multi-Agent Debate</h3>
        <span className="text-xs text-slate-400 font-mono">{transcript.length} agents · live debate</span>
      </div>

      <div className="space-y-3">
        {transcript.map((msg, i) => {
          const cfg = AGENT_CONFIG[msg.agent] || { icon: Shield, color: '#6366f1', bg: 'rgba(99,102,241,0.1)' };
          const Icon = cfg.icon;
          const isExpanded = expanded === i;
          return (
            <div key={i} className="rounded-xl border border-white/5 overflow-hidden" style={{ backgroundColor: cfg.bg }}>
              <button
                onClick={() => setExpanded(isExpanded ? null : i)}
                className="w-full p-4 flex items-start gap-3 text-left"
              >
                <div className="p-2 rounded-lg" style={{ backgroundColor: `${cfg.color}20` }}>
                  <Icon className="w-4 h-4" style={{ color: cfg.color }} />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-mono text-sm font-bold" style={{ color: cfg.color }}>{msg.agent}</span>
                    <span className="text-xs text-slate-500 font-mono">
                      {(msg.confidence * 100).toFixed(0)}% confidence
                    </span>
                  </div>
                  <p className="text-sm text-slate-300 line-clamp-2">{msg.stance}</p>
                </div>
                {isExpanded ? (
                  <ChevronUp className="w-4 h-4 text-slate-500 flex-shrink-0 mt-1" />
                ) : (
                  <ChevronDown className="w-4 h-4 text-slate-500 flex-shrink-0 mt-1" />
                )}
              </button>

              {isExpanded && (
                <div className="px-4 pb-4 space-y-3 border-t border-white/5 pt-3">
                  <p className="text-sm text-slate-300 leading-relaxed">{msg.argument}</p>
                  {msg.evidence?.length > 0 && (
                    <div className="space-y-1">
                      <p className="text-xs text-slate-500 font-mono uppercase tracking-wider">Evidence</p>
                      {msg.evidence.map((ev, j) => (
                        <div key={j} className="flex items-start gap-2 text-xs text-slate-400">
                          <span style={{ color: cfg.color }}>▸</span>
                          <span>{ev}</span>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>

      {synthesis && (
        <div className="border-t border-indigo-500/20 pt-4 space-y-3">
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-indigo-400 pulse-dot" />
            <span className="text-sm font-bold text-indigo-300 font-mono">SYNTHESIS</span>
          </div>
          <p className="text-sm text-slate-300 leading-relaxed">{synthesis.synthesis}</p>
          {synthesis.priority_actions?.length > 0 && (
            <div className="space-y-1">
              <p className="text-xs text-slate-500 font-mono uppercase tracking-wider">Priority Actions</p>
              {synthesis.priority_actions.map((action, i) => (
                <div key={i} className="flex items-start gap-2 text-xs text-emerald-400">
                  <span>→</span><span>{action}</span>
                </div>
              ))}
            </div>
          )}
          <p className="text-xs text-indigo-300 font-mono border-l-2 border-indigo-500/40 pl-3 italic">
            {synthesis.final_verdict}
          </p>
        </div>
      )}
    </div>
  );
}
