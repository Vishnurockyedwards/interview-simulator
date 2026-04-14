import { useState, useEffect, useRef } from 'react';
import { Clock } from 'lucide-react';

export default function Timer({ mode = 'up', initialSeconds = 0, onTimeUp }) {
  const [seconds, setSeconds] = useState(initialSeconds);
  const intervalRef = useRef(null);

  useEffect(() => {
    intervalRef.current = setInterval(() => {
      setSeconds((prev) => {
        if (mode === 'down') {
          if (prev <= 1) {
            clearInterval(intervalRef.current);
            onTimeUp?.();
            return 0;
          }
          return prev - 1;
        }
        return prev + 1;
      });
    }, 1000);
    return () => clearInterval(intervalRef.current);
  }, [mode, onTimeUp]);

  const formatTime = (total) => {
    const m = Math.floor(total / 60);
    const s = total % 60;
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  const isWarning = mode === 'down' && seconds <= 60 && seconds > 0;

  return (
    <div
      className={`inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-mono font-semibold backdrop-blur-md border transition-all ${
        isWarning
          ? 'bg-rose-500/15 border-rose-500/40 text-rose-300 animate-pulse'
          : 'bg-white/5 border-white/10 text-slate-200'
      }`}
    >
      <Clock className="w-4 h-4 text-violet-400" />
      <span className="tabular-nums">{formatTime(seconds)}</span>
    </div>
  );
}
