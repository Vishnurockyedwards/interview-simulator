import { HelpCircle, Code, MessageSquare, Lightbulb, Cpu } from 'lucide-react';

const typeBadges = {
  technical: { label: 'Technical', ring: 'from-violet-500 to-fuchsia-500', icon: Code },
  behavioral: { label: 'Behavioral', ring: 'from-emerald-500 to-green-400', icon: MessageSquare },
  situational: { label: 'Situational', ring: 'from-amber-500 to-orange-500', icon: Lightbulb },
  mixed: { label: 'Mixed', ring: 'from-cyan-500 to-blue-500', icon: Cpu },
  default: { label: 'Question', ring: 'from-slate-500 to-slate-400', icon: HelpCircle },
};

export default function QuestionCard({ question, questionNumber, totalQuestions }) {
  const questionText = question?.question_text || question?.text || question?.question || '';
  const questionType = question?.question_type || question?.type || question?.category || 'default';
  const badge = typeBadges[questionType] || typeBadges.default;
  const BadgeIcon = badge.icon;
  const progress = (questionNumber / totalQuestions) * 100;

  return (
    <div className="relative group animate-slide-up">
      <div className="absolute -inset-1 bg-gradient-to-r from-violet-500/30 via-fuchsia-500/20 to-cyan-500/30 rounded-3xl blur-xl opacity-60 group-hover:opacity-100 transition-opacity duration-700" />
      <div className="relative surface glow-border p-8 sm:p-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-6 flex-wrap gap-3">
          <div className="flex items-center gap-3">
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${badge.ring} flex items-center justify-center shadow-lg`}>
              <BadgeIcon className="w-5 h-5 text-white" />
            </div>
            <div>
              <div className="text-[10px] uppercase tracking-[0.2em] text-slate-500 font-mono">
                Question {questionNumber} / {totalQuestions}
              </div>
              <div className="text-sm font-semibold text-white">{badge.label}</div>
            </div>
          </div>
          <div className="text-xs font-mono text-slate-400">
            <span className="text-white font-bold">{Math.round(progress)}%</span> complete
          </div>
        </div>

        {/* Progress */}
        <div className="w-full h-1.5 bg-white/5 rounded-full mb-8 overflow-hidden">
          <div
            className="h-full rounded-full bg-gradient-to-r from-violet-500 via-fuchsia-500 to-cyan-400 transition-all duration-1000 ease-out shadow-glow"
            style={{ width: `${progress}%` }}
          />
        </div>

        {/* Question */}
        <div className="relative">
          <span className="absolute -left-2 -top-6 text-8xl font-display font-bold text-violet-500/10 select-none pointer-events-none">
            "
          </span>
          <h3 className="relative text-2xl sm:text-3xl font-display font-semibold text-white leading-snug tracking-tight">
            {questionText}
          </h3>
        </div>
      </div>
    </div>
  );
}
