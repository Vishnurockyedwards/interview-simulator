import { HelpCircle, Code, MessageSquare, Lightbulb } from 'lucide-react';

const typeBadges = {
  technical: {
    label: 'Technical',
    color: 'bg-blue-100 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300',
    icon: Code,
  },
  behavioral: {
    label: 'Behavioral',
    color: 'bg-green-100 dark:bg-green-950/50 text-green-700 dark:text-green-300',
    icon: MessageSquare,
  },
  situational: {
    label: 'Situational',
    color: 'bg-amber-100 dark:bg-amber-950/50 text-amber-700 dark:text-amber-300',
    icon: Lightbulb,
  },
  default: {
    label: 'Question',
    color: 'bg-gray-100 dark:bg-gray-800 text-gray-700 dark:text-gray-300',
    icon: HelpCircle,
  },
};

export default function QuestionCard({
  question,
  questionNumber,
  totalQuestions,
}) {
  const questionText = question?.text || question?.question || '';
  const questionType = question?.type || question?.category || 'default';
  const badge = typeBadges[questionType] || typeBadges.default;
  const BadgeIcon = badge.icon;

  return (
    <div className="glass-card p-6 sm:p-8 animate-slide-up">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <span className="text-sm font-medium text-gray-500 dark:text-gray-400">
            Question {questionNumber} of {totalQuestions}
          </span>
          <span
            className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium ${badge.color}`}
          >
            <BadgeIcon className="w-3 h-3" />
            {badge.label}
          </span>
        </div>
      </div>

      {/* Progress bar */}
      <div className="w-full h-1.5 bg-gray-200 dark:bg-gray-700 rounded-full mb-6 overflow-hidden">
        <div
          className="h-full bg-gradient-to-r from-primary-500 to-purple-500 rounded-full transition-all duration-700 ease-out"
          style={{
            width: `${(questionNumber / totalQuestions) * 100}%`,
          }}
        />
      </div>

      {/* Question text */}
      <h3 className="text-xl sm:text-2xl font-semibold text-gray-900 dark:text-white leading-relaxed">
        {questionText}
      </h3>
    </div>
  );
}
