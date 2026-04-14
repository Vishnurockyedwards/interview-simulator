import { TrendingUp, TrendingDown } from 'lucide-react';

const palette = {
  primary: { ring: 'from-violet-500 to-fuchsia-500', glow: 'bg-violet-500/20' },
  green:   { ring: 'from-emerald-500 to-green-400', glow: 'bg-emerald-500/20' },
  amber:   { ring: 'from-amber-500 to-orange-500',  glow: 'bg-amber-500/20' },
  blue:    { ring: 'from-cyan-500 to-blue-500',     glow: 'bg-cyan-500/20' },
};

export default function AnalyticsCard({ icon: Icon, label, value, change, color = 'primary' }) {
  const p = palette[color] || palette.primary;
  const changeNum = parseFloat(change);
  const isPositive = changeNum > 0;
  const hasChange = change !== undefined && !isNaN(changeNum) && changeNum !== 0;

  return (
    <div className="group relative surface p-6 card-hover overflow-hidden">
      <div className={`absolute -top-10 -right-10 w-32 h-32 rounded-full ${p.glow} blur-2xl opacity-60 group-hover:opacity-100 transition-opacity`} />
      <div className="relative">
        <div className="flex items-start justify-between">
          <div className={`p-3 rounded-xl bg-gradient-to-br ${p.ring} shadow-lg`}>
            <Icon className="w-5 h-5 text-white" />
          </div>
          {hasChange && (
            <div
              className={`flex items-center gap-1 text-xs font-semibold px-2.5 py-1 rounded-full backdrop-blur ${
                isPositive
                  ? 'bg-emerald-500/15 border border-emerald-500/30 text-emerald-300'
                  : 'bg-rose-500/15 border border-rose-500/30 text-rose-300'
              }`}
            >
              {isPositive ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
              {Math.abs(changeNum)}%
            </div>
          )}
        </div>
        <div className="mt-5">
          <p className="text-3xl font-display font-bold text-white tracking-tight">{value}</p>
          <p className="text-sm text-slate-400 mt-1">{label}</p>
        </div>
      </div>
    </div>
  );
}
