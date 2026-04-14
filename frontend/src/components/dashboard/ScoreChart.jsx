import {
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Area, AreaChart,
} from 'recharts';
import { TrendingUp } from 'lucide-react';

const CustomTooltip = ({ active, payload, label }) => {
  if (!active || !payload?.length) return null;
  return (
    <div className="surface p-3 !rounded-xl text-sm border border-white/20">
      <p className="text-slate-400 text-xs mb-1 font-mono">{label}</p>
      <p className="font-semibold gradient-text-static">
        Score: <span className="text-white">{payload[0].value}%</span>
      </p>
    </div>
  );
};

export default function ScoreChart({ data = [] }) {
  const chartData =
    data.length > 0
      ? data
      : [
          { date: 'Mon', score: 65 },
          { date: 'Tue', score: 72 },
          { date: 'Wed', score: 68 },
          { date: 'Thu', score: 78 },
          { date: 'Fri', score: 82 },
          { date: 'Sat', score: 85 },
          { date: 'Sun', score: 88 },
        ];

  return (
    <div className="surface p-6 h-full">
      <div className="flex items-center justify-between mb-6">
        <div>
          <h3 className="text-lg font-display font-semibold text-white">Score Trends</h3>
          <p className="text-xs text-slate-400 mt-0.5">Your weekly trajectory</p>
        </div>
        <div className="pill">
          <TrendingUp className="w-3 h-3 text-emerald-400" />
          Improving
        </div>
      </div>
      <div className="h-72">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={chartData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
            <defs>
              <linearGradient id="scoreGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#a855f7" stopOpacity={0.5} />
                <stop offset="50%" stopColor="#ec4899" stopOpacity={0.2} />
                <stop offset="95%" stopColor="#22d3ee" stopOpacity={0} />
              </linearGradient>
              <linearGradient id="strokeGradient" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0%" stopColor="#a855f7" />
                <stop offset="50%" stopColor="#ec4899" />
                <stop offset="100%" stopColor="#22d3ee" />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 6" stroke="rgba(255,255,255,0.08)" />
            <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
            <YAxis domain={[0, 100]} tick={{ fontSize: 11, fill: '#94a3b8' }} axisLine={false} tickLine={false} />
            <Tooltip content={<CustomTooltip />} cursor={{ stroke: 'rgba(168,85,247,0.3)', strokeWidth: 1 }} />
            <Area
              type="monotone"
              dataKey="score"
              stroke="url(#strokeGradient)"
              strokeWidth={3}
              fill="url(#scoreGradient)"
              dot={{ r: 4, fill: '#a855f7', strokeWidth: 2, stroke: '#fff' }}
              activeDot={{ r: 7, fill: '#ec4899', strokeWidth: 3, stroke: '#fff' }}
            />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
}
