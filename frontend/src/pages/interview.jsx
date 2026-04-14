import { useState } from 'react';
import { useInterview } from '../hooks/useInterview';
import QuestionCard from '../components/interview/QuestionCard';
import AnswerInput from '../components/interview/AnswerInput';
import VoiceRecorder from '../components/interview/VoiceRecorder';
import Timer from '../components/interview/Timer';
import Button from '../components/common/Button';
import Loader from '../components/common/Loader';
import {
  Play,
  Keyboard,
  Mic,
  Trophy,
  Star,
  MessageSquare,
  RotateCcw,
  ArrowRight,
  Briefcase,
  Zap,
  Target,
  Flame,
  Sparkles,
  TrendingUp,
} from 'lucide-react';

const roles = [
  'Frontend Developer',
  'Backend Developer',
  'Full Stack Developer',
  'Data Scientist',
  'DevOps Engineer',
  'Product Manager',
  'UI/UX Designer',
  'Mobile Developer',
  'Cloud Architect',
  'Machine Learning Engineer',
];

const difficulties = [
  { value: 'easy',   label: 'Easy',   desc: 'Fundamentals & warm-up',        icon: Zap,   ring: 'from-emerald-500 to-green-400' },
  { value: 'medium', label: 'Medium', desc: 'Intermediate problem-solving',  icon: Target,ring: 'from-amber-500 to-orange-500' },
  { value: 'hard',   label: 'Hard',   desc: 'Senior / system-design level',  icon: Flame, ring: 'from-rose-500 to-red-500' },
];

export default function InterviewPage() {
  const {
    stage, interview, currentQuestion, questionIndex, totalQuestions,
    answers, results, loading, error,
    startInterview, submitAnswer, submitVoiceAnswer, reset, STAGES,
  } = useInterview();

  const [config, setConfig] = useState({ role: roles[0], difficulty: 'medium', numQuestions: 5 });
  const [inputMode, setInputMode] = useState('text');

  // SETUP
  if (stage === STAGES.SETUP) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-16 animate-fade-in">
        <div className="text-center mb-12">
          <span className="pill mb-4">
            <Sparkles className="w-3 h-3 text-violet-400" />
            Session Setup
          </span>
          <h1 className="text-4xl sm:text-6xl font-display font-bold text-white tracking-tight mt-4">
            Configure your <span className="gradient-text">loop</span>
          </h1>
          <p className="mt-4 text-lg text-slate-400 max-w-xl mx-auto">
            Pick a role, pick your pain threshold, and we'll do the rest.
          </p>
        </div>

        <div className="relative">
          <div className="absolute -inset-2 bg-gradient-to-r from-violet-500/20 via-fuchsia-500/15 to-cyan-500/20 rounded-[2rem] blur-xl opacity-60" />
          <div className="relative surface glow-border p-8 sm:p-10 space-y-8">
            {/* Role */}
            <div>
              <label className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-3">
                <Briefcase className="w-4 h-4 text-violet-400" />
                Job Role
              </label>
              <select
                value={config.role}
                onChange={(e) => setConfig((p) => ({ ...p, role: e.target.value }))}
                className="input-field appearance-none pr-10 bg-no-repeat"
                style={{
                  backgroundImage:
                    "url(\"data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 20 20' fill='%23a855f7'><path d='M5.5 7.5L10 12l4.5-4.5z'/></svg>\")",
                  backgroundPosition: 'right 1rem center',
                  backgroundSize: '20px',
                }}
              >
                {roles.map((r) => (
                  <option key={r} value={r} className="bg-ink-900">{r}</option>
                ))}
              </select>
            </div>

            {/* Difficulty */}
            <div>
              <label className="flex items-center gap-2 text-sm font-semibold text-slate-200 mb-3">
                <Flame className="w-4 h-4 text-violet-400" />
                Difficulty
              </label>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {difficulties.map((d) => {
                  const Icon = d.icon;
                  const selected = config.difficulty === d.value;
                  return (
                    <button
                      key={d.value}
                      onClick={() => setConfig((p) => ({ ...p, difficulty: d.value }))}
                      className={`relative p-5 rounded-2xl text-left transition-all duration-300 overflow-hidden group ${
                        selected
                          ? 'bg-white/[0.08] border border-white/30 shadow-glow'
                          : 'bg-white/[0.03] border border-white/10 hover:bg-white/[0.06] hover:border-white/20'
                      }`}
                    >
                      {selected && (
                        <div className={`absolute -top-10 -right-10 w-32 h-32 rounded-full bg-gradient-to-br ${d.ring} opacity-30 blur-2xl`} />
                      )}
                      <div className={`relative inline-flex w-10 h-10 rounded-xl bg-gradient-to-br ${d.ring} items-center justify-center shadow-lg mb-3`}>
                        <Icon className="w-5 h-5 text-white" />
                      </div>
                      <p className="relative font-display font-semibold text-white">{d.label}</p>
                      <p className="relative text-xs text-slate-400 mt-0.5">{d.desc}</p>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Count */}
            <div>
              <div className="flex items-center justify-between mb-3">
                <label className="flex items-center gap-2 text-sm font-semibold text-slate-200">
                  <Target className="w-4 h-4 text-violet-400" />
                  Number of Questions
                </label>
                <span className="text-2xl font-display font-bold gradient-text">{config.numQuestions}</span>
              </div>
              <input
                type="range"
                min={3}
                max={15}
                value={config.numQuestions}
                onChange={(e) => setConfig((p) => ({ ...p, numQuestions: parseInt(e.target.value, 10) }))}
                className="w-full"
              />
              <div className="flex justify-between text-xs text-slate-500 mt-2 font-mono">
                <span>3 · quick</span>
                <span>15 · marathon</span>
              </div>
            </div>

            {error && (
              <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
                {error}
              </div>
            )}

            <Button onClick={() => startInterview(config)} loading={loading} size="xl" className="w-full">
              <Play className="w-4 h-4" />
              Start Interview
            </Button>
          </div>
        </div>

        {/* Perks row */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-8">
          {[
            { icon: Zap, label: 'Instant feedback' },
            { icon: Mic, label: 'Voice or text' },
            { icon: TrendingUp, label: 'Tracked over time' },
          ].map((p, i) => {
            const Icon = p.icon;
            return (
              <div key={i} className="surface p-4 flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-violet-500 to-cyan-400 flex items-center justify-center">
                  <Icon className="w-5 h-5 text-white" />
                </div>
                <span className="text-sm text-slate-200 font-medium">{p.label}</span>
              </div>
            );
          })}
        </div>
      </div>
    );
  }

  // IN PROGRESS
  if (stage === STAGES.IN_PROGRESS) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-10">
        {/* Header */}
        <div className="flex items-center justify-between mb-8 flex-wrap gap-3">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-violet-500 to-cyan-400 flex items-center justify-center shadow-glow">
              <Briefcase className="w-5 h-5 text-white" />
            </div>
            <div>
              <p className="text-sm font-semibold text-white">{config.role}</p>
              <p className="text-xs text-slate-400 capitalize flex items-center gap-1.5">
                <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                Live · {config.difficulty}
              </p>
            </div>
          </div>
          <Timer mode="up" />
        </div>

        {currentQuestion && (
          <QuestionCard
            question={currentQuestion}
            questionNumber={questionIndex + 1}
            totalQuestions={totalQuestions}
          />
        )}

        {/* Mode toggle */}
        <div className="flex items-center justify-center gap-2 my-8">
          <div className="inline-flex p-1 rounded-2xl bg-white/5 border border-white/10 backdrop-blur">
            <button
              onClick={() => setInputMode('text')}
              className={`flex items-center gap-2 px-5 py-2 rounded-xl text-sm font-medium transition-all ${
                inputMode === 'text'
                  ? 'bg-gradient-to-r from-violet-500 to-fuchsia-500 text-white shadow-lg'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Keyboard className="w-4 h-4" />
              Text
            </button>
            <button
              onClick={() => setInputMode('voice')}
              className={`flex items-center gap-2 px-5 py-2 rounded-xl text-sm font-medium transition-all ${
                inputMode === 'voice'
                  ? 'bg-gradient-to-r from-violet-500 to-fuchsia-500 text-white shadow-lg'
                  : 'text-slate-400 hover:text-white'
              }`}
            >
              <Mic className="w-4 h-4" />
              Voice
            </button>
          </div>
        </div>

        {inputMode === 'text' ? (
          <AnswerInput onSubmit={submitAnswer} loading={loading} />
        ) : (
          <VoiceRecorder onSubmit={submitVoiceAnswer} loading={loading} />
        )}

        {error && (
          <div className="mt-4 p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 text-rose-300 text-sm">
            {error}
          </div>
        )}
      </div>
    );
  }

  // SUBMITTING
  if (stage === STAGES.SUBMITTING) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-32">
        <Loader size="lg" text="Evaluating your performance…" />
      </div>
    );
  }

  // COMPLETED
  if (stage === STAGES.COMPLETED) {
    const overallScore = Math.round(results?.overallScore ?? results?.score ?? 0);
    const feedback = results?.feedback || results?.summary || '';
    const questionResults = results?.results || results?.answers || answers || [];

    const tone =
      overallScore >= 80 ? { label: 'Exceptional', ring: 'from-emerald-400 to-cyan-400' } :
      overallScore >= 60 ? { label: 'Solid work', ring: 'from-violet-500 to-fuchsia-500' } :
      overallScore >= 40 ? { label: 'Getting there', ring: 'from-amber-500 to-orange-500' } :
                           { label: 'Keep grinding', ring: 'from-rose-500 to-red-500' };

    return (
      <div className="max-w-4xl mx-auto px-4 py-12 animate-fade-in">
        <div className="text-center mb-10">
          <div className="relative inline-block mb-6">
            <div className="absolute inset-0 bg-gradient-to-br from-violet-500 to-cyan-400 blur-2xl opacity-60 animate-pulse" />
            <div className="relative w-24 h-24 rounded-full bg-gradient-to-br from-violet-500 via-fuchsia-500 to-cyan-400 flex items-center justify-center shadow-glow">
              <Trophy className="w-12 h-12 text-white" />
            </div>
          </div>
          <h1 className="text-4xl sm:text-5xl font-display font-bold text-white">Interview complete</h1>
          <p className="mt-2 text-slate-400">Here's the tape — let's break it down.</p>
        </div>

        {/* Score gauge */}
        <div className="relative mb-8">
          <div className="absolute -inset-1 bg-gradient-to-r from-violet-500/30 via-fuchsia-500/20 to-cyan-500/30 rounded-3xl blur-xl opacity-60" />
          <div className="relative surface glow-border p-10 text-center">
            <div className="inline-flex items-center gap-2 pill mb-4">
              <Star className="w-3 h-3 text-amber-400 fill-amber-400" />
              {tone.label}
            </div>
            <div className="relative inline-block">
              <svg className="w-48 h-48 -rotate-90" viewBox="0 0 100 100">
                <circle cx="50" cy="50" r="44" fill="none" stroke="rgba(255,255,255,0.08)" strokeWidth="8" />
                <circle
                  cx="50" cy="50" r="44" fill="none"
                  stroke="url(#scoreGrad)"
                  strokeWidth="8" strokeLinecap="round"
                  strokeDasharray={`${(overallScore / 100) * 276.5} 276.5`}
                  className="transition-all duration-1000 ease-out"
                />
                <defs>
                  <linearGradient id="scoreGrad" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" stopColor="#a855f7" />
                    <stop offset="50%" stopColor="#ec4899" />
                    <stop offset="100%" stopColor="#22d3ee" />
                  </linearGradient>
                </defs>
              </svg>
              <div className="absolute inset-0 flex flex-col items-center justify-center">
                <div className="text-6xl font-display font-bold gradient-text">{overallScore}</div>
                <div className="text-xs uppercase tracking-[0.25em] text-slate-400 font-mono">Overall</div>
              </div>
            </div>
          </div>
        </div>

        {feedback && (
          <div className="surface p-6 mb-8">
            <h3 className="font-display font-semibold text-white mb-3 flex items-center gap-2">
              <MessageSquare className="w-5 h-5 text-violet-400" />
              AI Feedback
            </h3>
            <p className="text-slate-300 text-[15px] leading-relaxed">{feedback}</p>
          </div>
        )}

        <div className="space-y-4 mb-10">
          <h3 className="font-display font-semibold text-white text-lg flex items-center gap-2">
            <Target className="w-5 h-5 text-violet-400" />
            Per-Question Breakdown
          </h3>
          {questionResults.map((item, index) => {
            const s = Math.round(item.score ?? 0);
            const color = s >= 70 ? 'text-emerald-400' : s >= 40 ? 'text-amber-400' : 'text-rose-400';
            const ring = s >= 70 ? 'from-emerald-500 to-green-400' : s >= 40 ? 'from-amber-500 to-orange-500' : 'from-rose-500 to-red-500';
            return (
              <div key={index} className="surface p-5">
                <div className="flex items-start justify-between gap-4 mb-3">
                  <div className="flex items-center gap-3">
                    <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${ring} flex items-center justify-center shadow-lg text-white text-sm font-bold`}>
                      Q{index + 1}
                    </div>
                    <span className="text-sm text-slate-400">Answer review</span>
                  </div>
                  <div className={`text-2xl font-display font-bold ${color}`}>{s}%</div>
                </div>
                <p className="text-sm text-slate-200 leading-relaxed mb-3">{item.answer}</p>
                {item.feedback && (
                  <div className="rounded-xl bg-white/[0.03] border border-white/10 p-3">
                    <p className="text-xs text-slate-400 leading-relaxed">{item.feedback}</p>
                  </div>
                )}
              </div>
            );
          })}
        </div>

        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Button onClick={reset} size="lg">
            <RotateCcw className="w-4 h-4" />
            Practice Again
          </Button>
          <Button variant="secondary" size="lg" onClick={() => (window.location.href = '/dashboard')}>
            View Dashboard
            <ArrowRight className="w-4 h-4" />
          </Button>
        </div>
      </div>
    );
  }

  return null;
}
