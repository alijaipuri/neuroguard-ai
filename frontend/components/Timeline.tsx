'use client';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine } from 'recharts';

interface TimelinePoint {
  audit_id: string;
  timestamp: string;
  heatmap?: { overall_risk: number };
}

interface Props {
  data: TimelinePoint[];
  projectName: string;
}

function getRiskColor(score: number) {
  if (score >= 80) return '#dc2626';
  if (score >= 60) return '#ea580c';
  if (score >= 40) return '#d97706';
  return '#16a34a';
}

const CustomDot = (props: any) => {
  const { cx, cy, payload } = props;
  const risk = payload?.heatmap?.overall_risk || 0;
  const color = getRiskColor(risk);
  return (
    <g>
      <circle cx={cx} cy={cy} r={6} fill={color} stroke="white" strokeWidth={2} />
      <circle cx={cx} cy={cy} r={10} fill={color} fillOpacity={0.2} />
    </g>
  );
};

export default function Timeline({ data, projectName }: Props) {
  const chartData = data.map((d, i) => ({
    name: `#${i + 1}`,
    risk: d.heatmap?.overall_risk || 0,
    audit_id: d.audit_id,
    date: new Date(d.timestamp).toLocaleDateString(),
  }));

  return (
    <div className="glass-card glow-border p-6 space-y-4">
      <div className="flex items-center justify-between">
        <h3 className="font-display font-bold text-lg text-white">Safety Timeline</h3>
        <span className="text-xs text-slate-400 font-mono">{projectName}</span>
      </div>

      {chartData.length < 2 ? (
        <div className="h-40 flex items-center justify-center text-slate-500 text-sm">
          Run more audits to see the improvement timeline
        </div>
      ) : (
        <div className="h-48">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData} margin={{ top: 10, right: 10, bottom: 0, left: -20 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="rgba(99,102,241,0.1)" />
              <XAxis dataKey="name" tick={{ fill: '#94a3b8', fontSize: 11 }} />
              <YAxis domain={[0, 100]} tick={{ fill: '#94a3b8', fontSize: 11 }} />
              <Tooltip
                contentStyle={{ backgroundColor: '#0a0a2e', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 8, fontSize: 12 }}
                labelStyle={{ color: '#e2e8f0' }}
                formatter={(v: any) => [`${v.toFixed(1)}%`, 'Risk Score']}
                labelFormatter={(l: any, payload: any) => payload?.[0]?.payload?.date || l}
              />
              <ReferenceLine y={80} stroke="#dc262640" strokeDasharray="4 4" label={{ value: 'CRITICAL', fill: '#dc2626', fontSize: 10 }} />
              <ReferenceLine y={60} stroke="#ea580c40" strokeDasharray="4 4" />
              <Line
                type="monotone" dataKey="risk"
                stroke="#6366f1" strokeWidth={2}
                dot={<CustomDot />}
                activeDot={{ r: 8 }}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}
    </div>
  );
}
