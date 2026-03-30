import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function AnalyticsCard({ icon: Icon, label, value, change, color = 'primary' }) {
  const colorMap = {
    primary: 'from-primary-500 to-purple-500',
    green: 'from-green-500 to-emerald-500',
    amber: 'from-amber-500 to-orange-500',
    blue: 'from-blue-500 to-cyan-500',
  };

  const bgColorMap = {
    primary: 'bg-primary-50 dark:bg-primary-950/30',
    green: 'bg-green-50 dark:bg-green-950/30',
    amber: 'bg-amber-50 dark:bg-amber-950/30',
    blue: 'bg-blue-50 dark:bg-blue-950/30',
  };

  const changeNum = parseFloat(change);
  const isPositive = changeNum > 0;
  const isNeutral = changeNum === 0 || isNaN(changeNum);

  return (
    <div className="glass-card p-6 card-hover">
      <div className="flex items-start justify-between">
        <div className={`p-3 rounded-xl ${bgColorMap[color]}`}>
          <Icon className={`w-5 h-5 bg-gradient-to-r ${colorMap[color]} bg-clip-text`} style={{ color: color === 'primary' ? '#6366f1' : color === 'green' ? '#22c55e' : color === 'amber' ? '#f59e0b' : '#3b82f6' }} />
        </div>
        {change !== undefined && !isNeutral && (
          <div
            className={`flex items-center gap-1 text-xs font-medium px-2 py-1 rounded-full ${
              isPositive
                ? 'bg-green-100 dark:bg-green-950/50 text-green-600 dark:text-green-400'
                : 'bg-red-100 dark:bg-red-950/50 text-red-600 dark:text-red-400'
            }`}
          >
            {isPositive ? (
              <TrendingUp className="w-3 h-3" />
            ) : (
              <TrendingDown className="w-3 h-3" />
            )}
            {Math.abs(changeNum)}%
          </div>
        )}
      </div>
      <div className="mt-4">
        <p className="text-2xl font-bold text-gray-900 dark:text-white">{value}</p>
        <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">{label}</p>
      </div>
    </div>
  );
}
