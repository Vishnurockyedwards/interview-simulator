import { useState } from 'react';
import { Send } from 'lucide-react';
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
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
      handleSubmit();
    }
  };

  const charCount = answer.length;
  const isOverLimit = charCount > MAX_CHARS;

  return (
    <div className="glass-card p-6 animate-fade-in">
      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
        Your Answer
      </label>

      <textarea
        value={answer}
        onChange={(e) => setAnswer(e.target.value)}
        onKeyDown={handleKeyDown}
        placeholder="Type your answer here... (Ctrl+Enter to submit)"
        rows={6}
        disabled={loading || disabled}
        className="input-field resize-none mb-3"
      />

      <div className="flex items-center justify-between">
        <span
          className={`text-xs ${
            isOverLimit
              ? 'text-red-500'
              : 'text-gray-400 dark:text-gray-500'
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
          <Send className="w-4 h-4 mr-2" />
          Submit Answer
        </Button>
      </div>
    </div>
  );
}
