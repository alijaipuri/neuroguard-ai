'use client';
import { useEffect, useState } from 'react';

interface Props {
  score: number;
  label: string;
  size?: number;
}

export default function RiskGauge({ score, label, size = 120 }: Props) {
  const [animated, setAnimated] = useState(0);
  useEffect(() => {
    const t = setTimeout(() => setAnimated(score), 300);
    return () => clearTimeout(t);
  }, [score]);

  const radius = 40;
  const circumference = 2 * Math.PI * radius;
  const arc = circumference * 0.75;
  const offset = arc - (arc * animated) / 100;
  const color = score >= 80 ? '#dc2626' : score >= 60 ? '#ea580c' : score >= 40 ? '#d97706' : '#16a34a';
  const rotation = -135;

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width={size} height={size * 0.8} viewBox="0 0 100 80">
        <circle
          cx="50" cy="55" r={radius} fill="none"
          stroke="rgba(99,102,241,0.15)" strokeWidth="8"
          strokeDasharray={`${arc} ${circumference}`}
          strokeDashoffset="0" strokeLinecap="round"
          transform={`rotate(${rotation} 50 55)`}
        />
        <circle
          cx="50" cy="55" r={radius} fill="none"
          stroke={color} strokeWidth="8"
          strokeDasharray={`${arc} ${circumference}`}
          strokeDashoffset={offset}
          strokeLinecap="round"
          transform={`rotate(${rotation} 50 55)`}
          style={{ transition: 'stroke-dashoffset 1.5s cubic-bezier(0.4,0,0.2,1)', filter: `drop-shadow(0 0 6px ${color})` }}
        />
        <text x="50" y="52" textAnchor="middle" className="font-mono" fontSize="16" fontWeight="bold" fill={color}>
          {animated.toFixed(0)}
        </text>
        <text x="50" y="63" textAnchor="middle" fontSize="7" fill="#94a3b8">/ 100</text>
      </svg>
      <span className="text-xs text-slate-400 font-mono uppercase tracking-wider">{label}</span>
    </div>
  );
}
