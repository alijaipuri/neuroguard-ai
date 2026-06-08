'use client';
import { useEffect, useState } from 'react';

interface HeatmapProps {
  heatmap: {
    bias_risk: number;
    privacy_risk: number;
    security_risk: number;
    compliance_risk: number;
    overall_risk: number;
    risk_level: string;
  };
}

function getRiskColor(score: number): string {
  if (score >= 80) return '#dc2626';
  if (score >= 60) return '#ea580c';
  if (score >= 40) return '#d97706';
  return '#16a34a';
}

function RiskBar({ label, value, delay = 0 }: { label: string; value: number; delay?: number }) {
  const [width, setWidth] = useState(0);
  useEffect(() => {
    const t = setTimeout(() => setWidth(value), 100 + delay);
    return () => clearTimeout(t);
  }, [value, delay]);

  const color = getRiskColor(value);
  const blocks = Math.round(value / 12.5);

  return (
    <div className="space-y-2">
      <div className="flex justify-between items-center">
        <span className="text-sm text-slate-300 font-medium">{label}</span>
        <div className="flex items-center gap-2">
          <div className="font-mono text-sm font-bold" style={{ color }}>{value.toFixed(0)}%</div>
          <div className="flex gap-0.5">
            {Array.from({ length: 8 }).map((_, i) => (
              <div
                key={i}
                className="w-3 h-4 rounded-sm transition-all duration-500"
                style={{
                  transitionDelay: `${i * 50 + delay}ms`,
                  backgroundColor: i < blocks ? color : 'rgba(99,102,241,0.15)',
                  boxShadow: i < blocks ? `0 0 6px ${color}60` : 'none'
                }}
              />
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default function HeatmapCard({ heatmap }: HeatmapProps) {
  const riskColor = getRiskColor(heatmap.overall_risk);
  const [animated, setAnimated] = useState(false);
  useEffect(() => { setAnimated(true); }, []);

  return (
    <div className="glass-card glow-border p-6 space-y-5">
      <div className="flex items-center justify-between">
        <h3 className="font-display font-bold text-lg text-white">Risk Heatmap</h3>
        <div
          className="px-3 py-1 rounded-full text-xs font-bold font-mono border"
          style={{ color: riskColor, borderColor: `${riskColor}40`, backgroundColor: `${riskColor}10` }}
        >
          {heatmap.risk_level}
        </div>
      </div>

      <div className="space-y-4">
        <RiskBar label="Bias Risk" value={heatmap.bias_risk} delay={0} />
        <RiskBar label="Privacy Risk" value={heatmap.privacy_risk} delay={100} />
        <RiskBar label="Security Risk" value={heatmap.security_risk} delay={200} />
        <RiskBar label="Compliance Risk" value={heatmap.compliance_risk} delay={300} />
      </div>

      <div className="border-t border-indigo-500/20 pt-4">
        <div className="flex items-center justify-between">
          <span className="text-sm text-slate-400">Overall Risk Score</span>
          <div className="flex items-center gap-3">
            <div className="relative w-16 h-16">
              <svg viewBox="0 0 36 36" className="w-16 h-16 -rotate-90">
                <circle cx="18" cy="18" r="15.9" fill="none" stroke="rgba(99,102,241,0.15)" strokeWidth="3" />
                <circle
                  cx="18" cy="18" r="15.9" fill="none"
                  stroke={riskColor} strokeWidth="3"
                  strokeDasharray={`${animated ? heatmap.overall_risk : 0} 100`}
                  strokeDashoffset="0"
                  strokeLinecap="round"
                  style={{ transition: 'stroke-dasharray 1.5s cubic-bezier(0.4,0,0.2,1) 0.5s' }}
                />
              </svg>
              <div className="absolute inset-0 flex items-center justify-center">
                <span className="text-xs font-bold font-mono" style={{ color: riskColor }}>
                  {heatmap.overall_risk.toFixed(0)}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
