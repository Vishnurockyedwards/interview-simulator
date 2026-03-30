import { AlertTriangle, ArrowRight } from 'lucide-react';

const defaultWeakAreas = [
  {
    topic: 'System Design',
    score: 45,
    suggestion: 'Practice designing distributed systems and scalability patterns.',
  },
  {
    topic: 'Behavioral Questions',
    score: 55,
    suggestion: 'Use the STAR method for structuring your responses.',
  },
  {
    topic: 'Data Structures',
    score: 60,
    suggestion: 'Review trees, graphs, and dynamic programming problems.',
  },
];

export default function WeakAreas({ areas = [] }) {
  const items = areas.length > 0 ? areas : defaultWeakAreas;

  return (
    <div className="glass-card p-6">
      <div className="flex items-center gap-2 mb-6">
        <AlertTriangle className="w-5 h-5 text-amber-500" />
        <h3 className="text-lg font-semibold text-gray-900 dark:text-white">
          Areas to Improve
        </h3>
      </div>

      <div className="space-y-4">
        {items.map((area, index) => (
          <div
            key={index}
            className="p-4 rounded-xl bg-gray-50 dark:bg-gray-800/50 border border-gray-100 dark:border-gray-700/50 transition-all hover:border-primary-200 dark:hover:border-primary-800"
          >
            <div className="flex items-center justify-between mb-2">
              <span className="font-medium text-gray-900 dark:text-white text-sm">
                {area.topic}
              </span>
              <span
                className={`text-sm font-semibold ${
                  area.score >= 70
                    ? 'text-green-600 dark:text-green-400'
                    : area.score >= 50
                    ? 'text-amber-600 dark:text-amber-400'
                    : 'text-red-600 dark:text-red-400'
                }`}
              >
                {area.score}%
              </span>
            </div>

            {/* Progress bar */}
            <div className="w-full h-2 bg-gray-200 dark:bg-gray-700 rounded-full mb-3 overflow-hidden">
              <div
                className={`h-full rounded-full transition-all duration-700 ${
                  area.score >= 70
                    ? 'bg-green-500'
                    : area.score >= 50
                    ? 'bg-amber-500'
                    : 'bg-red-500'
                }`}
                style={{ width: `${area.score}%` }}
              />
            </div>

            <p className="text-xs text-gray-500 dark:text-gray-400 flex items-start gap-1.5">
              <ArrowRight className="w-3 h-3 mt-0.5 flex-shrink-0 text-primary-500" />
              {area.suggestion}
            </p>
          </div>
        ))}
      </div>
    </div>
  );
}
