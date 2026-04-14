import { useState } from 'react';
import { Send, Keyboard } from 'lucide-react';
import Button from '../common/Button';

const MAX_CHARS = 3000;

export default function AnswerInput({ onSubmit, loading = false, disabled = false }) {
  const [answer, setAnswer] = useState('');

  const handleSubmit = () => {
    if (!answer.trim() || loading || disabled) return;
    onSubmit(answer.trim());
    setAnswer('');
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) handleSubmit();
  };

  const charCount = answer.length;
  const isOverLimit = charCount > MAX_CHARS;
  const pct = Math.min((charCount / MAX_CHARS) * 100, 100);

  return (
    <div className="relative group animate-fade-in">
      <div className="absolute -inset-1 bg-gradient-to-r from-violet-500/20 to-cyan-500/20 rounded-3xl blur-lg opacity-0 group-focus-within:opacity-100 transition-opacity duration-500" />
      <div className="relative surface p-6">
        <div className="flex items-center justify-between mb-3">
          <label className="flex items-center gap-2 text-sm font-semibold text-slate-200">
            <Keyboard className="w-4 h-4 text-violet-400" />
            Your Answer
          </label>
          <span className="text-[10px] uppercase tracking-widest text-slate-500 font-mono">
            Ctrl + Enter to submit
          </span>
        </div>

        <div className="relative">
          <textarea
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Take a breath, then explain your reasoning clearly..."
            rows={7}
            disabled={loading || disabled}
            className="input-field resize-none font-sans text-base leading-relaxed disabled:opacity-50"
          />
        </div>

        <div className="mt-4 flex items-center gap-4">
          <div className="flex-1 h-1.5 bg-white/5 rounded-full overflow-hidden">
            <div
              className={`h-full rounded-full transition-all duration-300 ${
                isOverLimit
                  ? 'bg-rose-500'
                  : 'bg-gradient-to-r from-violet-500 to-cyan-400'
              }`}
              style={{ width: `${pct}%` }}
            />
          </div>
          <span
            className={`text-xs font-mono whitespace-nowrap ${
              isOverLimit ? 'text-rose-400' : 'text-slate-400'
            }`}
          >
            {charCount}/{MAX_CHARS}
          </span>
          <Button
            onClick={handleSubmit}
            loading={loading}
            disabled={!answer.trim() || isOverLimit || disabled}
            size="md"
          >
            <Send className="w-4 h-4" />
            Submit
          </Button>
        </div>
      </div>
    </div>
  );
}
