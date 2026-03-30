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
  CheckCircle2,
  XCircle,
  ArrowRight,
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
  { value: 'easy', label: 'Easy', desc: 'Basic concepts and fundamentals', color: 'text-green-600 dark:text-green-400' },
  { value: 'medium', label: 'Medium', desc: 'Intermediate problem-solving', color: 'text-amber-600 dark:text-amber-400' },
  { value: 'hard', label: 'Hard', desc: 'Advanced topics and system design', color: 'text-red-600 dark:text-red-400' },
];

export default function InterviewPage() {
  const {
    stage,
    interview,
    currentQuestion,
    questionIndex,
    totalQuestions,
    answers,
    results,
    loading,
    error,
    startInterview,
    submitAnswer,
    submitVoiceAnswer,
    reset,
    STAGES,
  } = useInterview();

  const [config, setConfig] = useState({ role: roles[0], difficulty: 'medium', numQuestions: 5 });
  const [inputMode, setInputMode] = useState('text'); // 'text' | 'voice'

  // ---- SETUP STAGE ----
  if (stage === STAGES.SETUP) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12 animate-fade-in">
        <div className="text-center mb-10">
          <h1 className="text-3xl sm:text-4xl font-bold text-gray-900 dark:text-white">
            Start Your Interview
          </h1>
          <p className="mt-3 text-gray-500 dark:text-gray-400">
            Configure your practice session and get started.
          </p>
        </div>

        <div className="glass-card p-6 sm:p-8 space-y-6">
          {/* Role Selection */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Job Role
            </label>
            <select
              value={config.role}
              onChange={(e) => setConfig((p) => ({ ...p, role: e.target.value }))}
              className="input-field"
            >
              {roles.map((r) => (
                <option key={r} value={r}>
                  {r}
                </option>
              ))}
            </select>
          </div>

          {/* Difficulty */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Difficulty
            </label>
            <div className="grid grid-cols-3 gap-3">
              {difficulties.map((d) => (
                <button
                  key={d.value}
                  onClick={() => setConfig((p) => ({ ...p, difficulty: d.value }))}
                  className={`p-4 rounded-xl border-2 text-center transition-all ${
                    config.difficulty === d.value
                      ? 'border-primary-500 bg-primary-50 dark:bg-primary-950/30'
                      : 'border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600'
                  }`}
                >
                  <p className={`font-semibold text-sm ${d.color}`}>{d.label}</p>
                  <p className="text-xs text-gray-500 dark:text-gray-400 mt-1 hidden sm:block">
                    {d.desc}
                  </p>
                </button>
              ))}
            </div>
          </div>

          {/* Number of Questions */}
          <div>
            <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
              Number of Questions: {config.numQuestions}
            </label>
            <input
              type="range"
              min={3}
              max={15}
              value={config.numQuestions}
              onChange={(e) =>
                setConfig((p) => ({ ...p, numQuestions: parseInt(e.target.value, 10) }))
              }
              className="w-full accent-primary-500"
            />
            <div className="flex justify-between text-xs text-gray-400 mt-1">
              <span>3</span>
              <span>15</span>
            </div>
          </div>

          {error && (
            <div className="p-3 rounded-xl bg-red-50 dark:bg-red-950/30 border border-red-200 dark:border-red-800 text-red-600 dark:text-red-400 text-sm">
              {error}
            </div>
          )}

          <Button
            onClick={() => startInterview(config)}
            loading={loading}
            size="lg"
            className="w-full"
          >
            <Play className="w-4 h-4 mr-2" />
            Start Interview
          </Button>
        </div>
      </div>
    );
  }

  // ---- IN PROGRESS ----
  if (stage === STAGES.IN_PROGRESS) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-8">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-sm font-medium text-gray-500 dark:text-gray-400">
              {config.role} &middot;{' '}
              <span className="capitalize">{config.difficulty}</span>
            </h2>
          </div>
          <Timer mode="up" />
        </div>

        {/* Question */}
        {currentQuestion && (
          <QuestionCard
            question={currentQuestion}
            questionNumber={questionIndex + 1}
            totalQuestions={totalQuestions}
          />
        )}

        {/* Input mode toggle */}
        <div className="flex items-center justify-center gap-2 my-6">
          <button
            onClick={() => setInputMode('text')}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium transition-all ${
              inputMode === 'text'
                ? 'bg-primary-100 dark:bg-primary-950/50 text-primary-600 dark:text-primary-400'
                : 'text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'
            }`}
          >
            <Keyboard className="w-4 h-4" />
            Text
          </button>
          <button
            onClick={() => setInputMode('voice')}
            className={`flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-medium transition-all ${
              inputMode === 'voice'
                ? 'bg-primary-100 dark:bg-primary-950/50 text-primary-600 dark:text-primary-400'
                : 'text-gray-500 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-800'
            }`}
          >
            <Mic className="w-4 h-4" />
            Voice
          </button>
        </div>

        {/* Answer input */}
        {inputMode === 'text' ? (
          <AnswerInput onSubmit={submitAnswer} loading={loading} />
        ) : (
          <VoiceRecorder onSubmit={submitVoiceAnswer} loading={loading} />
        )}
      </div>
    );
  }

  // ---- SUBMITTING ----
  if (stage === STAGES.SUBMITTING) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-20">
        <Loader size="lg" text="Evaluating your interview performance..." />
      </div>
    );
  }

  // ---- COMPLETED ----
  if (stage === STAGES.COMPLETED) {
    const overallScore = results?.overallScore ?? results?.score ?? 0;
    const feedback = results?.feedback || results?.summary || '';
    const questionResults = results?.results || results?.answers || answers || [];

    return (
      <div className="max-w-3xl mx-auto px-4 py-12 animate-fade-in">
        <div className="text-center mb-10">
          <div className="w-20 h-20 mx-auto rounded-full gradient-bg flex items-center justify-center mb-4">
            <Trophy className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
            Interview Complete!
          </h1>
          <p className="mt-2 text-gray-500 dark:text-gray-400">
            Here&apos;s how you performed
          </p>
        </div>

        {/* Overall Score */}
        <div className="glass-card p-8 text-center mb-8">
          <div className="text-6xl font-bold gradient-text mb-2">{overallScore}%</div>
          <p className="text-gray-500 dark:text-gray-400">Overall Score</p>
          <div className="w-full max-w-xs mx-auto h-3 bg-gray-200 dark:bg-gray-700 rounded-full mt-4 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-primary-500 to-purple-500 transition-all duration-1000"
              style={{ width: `${overallScore}%` }}
            />
          </div>
        </div>

        {/* Overall Feedback */}
        {feedback && (
          <div className="glass-card p-6 mb-8">
            <h3 className="font-semibold text-gray-900 dark:text-white mb-2 flex items-center gap-2">
              <MessageSquare className="w-5 h-5 text-primary-500" />
              Feedback
            </h3>
            <p className="text-gray-600 dark:text-gray-300 text-sm leading-relaxed">
              {feedback}
            </p>
          </div>
        )}

        {/* Per-question results */}
        <div className="space-y-4 mb-8">
          <h3 className="font-semibold text-gray-900 dark:text-white">
            Question Breakdown
          </h3>
          {questionResults.map((item, index) => (
            <div key={index} className="glass-card p-5">
              <div className="flex items-start justify-between mb-2">
                <span className="text-sm font-medium text-gray-500 dark:text-gray-400">
                  Q{index + 1}
                </span>
                <span
                  className={`text-sm font-semibold ${
                    (item.score ?? 0) >= 70
                      ? 'text-green-600 dark:text-green-400'
                      : (item.score ?? 0) >= 40
                      ? 'text-amber-600 dark:text-amber-400'
                      : 'text-red-600 dark:text-red-400'
                  }`}
                >
                  {item.score ?? '-'}%
                </span>
              </div>
              <p className="text-sm text-gray-700 dark:text-gray-300 mb-2">
                {item.answer}
              </p>
              {item.feedback && (
                <p className="text-xs text-gray-500 dark:text-gray-400 bg-gray-50 dark:bg-gray-800/50 rounded-lg p-3">
                  {item.feedback}
                </p>
              )}
            </div>
          ))}
        </div>

        {/* Actions */}
        <div className="flex flex-col sm:flex-row gap-3 justify-center">
          <Button onClick={reset} size="lg">
            <RotateCcw className="w-4 h-4 mr-2" />
            Practice Again
          </Button>
          <Button
            variant="secondary"
            size="lg"
            onClick={() => (window.location.href = '/dashboard')}
          >
            View Dashboard
            <ArrowRight className="w-4 h-4 ml-2" />
          </Button>
        </div>
      </div>
    );
  }

  return null;
}
