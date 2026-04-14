import { AlertTriangle, ArrowRight, Flame } from 'lucide-react';

const defaults = [
  { topic: 'System Design', score: 45, suggestion: 'Practice distributed systems and scalability patterns.' },
  { topic: 'Behavioral',     score: 55, suggestion: 'Use STAR (Situation, Task, Action, Result) consistently.' },
  { topic: 'Data Structures',score: 60, suggestion: 'Review trees, graphs, and dynamic programming.' },
];

export default function WeakAreas({ areas = [] }) {
  const items = areas.length > 0 ? areas : defaults;

  return (
    <div className="surface p-6 h-full">
      <div className="flex items-center gap-2 mb-6">
        <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-amber-500 to-orange-500 flex items-center justify-center shadow-lg">
          <Flame className="w-5 h-5 text-white" />
        </div>
        <div>
          <h3 className="text-lg font-display font-semibold text-white">Focus Zones</h3>
          <p className="text-xs text-slate-400">Where to spend your next hour</p>
        </div>
      </div>

      <div className="space-y-3">
        {items.map((area, index) => {
          const color =
            area.score >= 70 ? { text: 'text-emerald-400', bar: 'from-emerald-500 to-green-400' } :
            area.score >= 50 ? { text: 'text-amber-400',   bar: 'from-amber-500 to-orange-500' } :
                               { text: 'text-rose-400',    bar: 'from-rose-500 to-red-500' };
          return (
            <div key={index} className="p-4 rounded-2xl bg-white/[0.03] border border-white/10 hover:border-white/20 transition-all">
              <div className="flex items-center justify-between mb-2">
                <span className="font-semibold text-white text-sm">{area.topic}</span>
                <span className={`text-sm font-mono font-bold ${color.text}`}>{area.score}%</span>
              </div>
              <div className="w-full h-1.5 bg-white/5 rounded-full mb-3 overflow-hidden">
                <div
                  className={`h-full rounded-full bg-gradient-to-r ${color.bar} transition-all duration-1000`}
                  style={{ width: `${area.score}%` }}
                />
              </div>
              <p className="text-xs text-slate-400 flex items-start gap-1.5 leading-relaxed">
                <ArrowRight className="w-3 h-3 mt-0.5 flex-shrink-0 text-violet-400" />
                {area.suggestion}
              </p>
            </div>
          );
        })}
      </div>
    </div>
  );
}
