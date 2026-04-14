import { useState, useEffect, useRef, useCallback } from 'react';
import { Mic, MicOff, Send, RotateCcw } from 'lucide-react';
import Button from '../common/Button';

export default function VoiceRecorder({ onSubmit, loading = false, disabled = false }) {
  const [isRecording, setIsRecording] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [isSupported, setIsSupported] = useState(true);
  const recognitionRef = useRef(null);

  useEffect(() => {
    const SpeechRecognition =
      window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) { setIsSupported(false); return; }

    const r = new SpeechRecognition();
    r.continuous = true;
    r.interimResults = true;
    r.lang = 'en-US';

    r.onresult = (event) => {
      let final = '', interim = '';
      for (let i = 0; i < event.results.length; i++) {
        const res = event.results[i];
        if (res.isFinal) final += res[0].transcript;
        else interim += res[0].transcript;
      }
      setTranscript(final + interim);
    };
    r.onerror = (e) => { if (e.error !== 'no-speech') setIsRecording(false); };
    r.onend = () => setIsRecording(false);

    recognitionRef.current = r;
    return () => r.abort();
  }, []);

  const startRecording = useCallback(() => {
    if (!recognitionRef.current) return;
    setTranscript('');
    try { recognitionRef.current.start(); setIsRecording(true); } catch {}
  }, []);

  const stopRecording = useCallback(() => {
    if (!recognitionRef.current) return;
    recognitionRef.current.stop();
    setIsRecording(false);
  }, []);

  const handleSubmit = () => {
    if (!transcript.trim() || loading || disabled) return;
    onSubmit(transcript.trim());
    setTranscript('');
  };
  const handleReset = () => { setTranscript(''); if (isRecording) stopRecording(); };

  if (!isSupported) {
    return (
      <div className="surface p-8 text-center">
        <MicOff className="w-10 h-10 text-slate-500 mx-auto mb-4" />
        <p className="text-slate-400 text-sm">
          Speech recognition isn't supported here.<br />
          Try Chrome or Edge for voice mode.
        </p>
      </div>
    );
  }

  return (
    <div className="surface p-8 animate-fade-in">
      <div className="text-center mb-6">
        <p className="text-xs uppercase tracking-[0.25em] text-slate-500 font-mono mb-1">
          {isRecording ? 'Listening…' : transcript ? 'Captured' : 'Voice Mode'}
        </p>
        <p className="text-sm text-slate-300">
          {isRecording ? 'Speak clearly — we\'re transcribing in real time' : 'Tap the mic to begin'}
        </p>
      </div>

      {/* Mic + pulse */}
      <div className="flex justify-center mb-8">
        <div className="relative">
          {isRecording && (
            <>
              <span className="absolute inset-0 rounded-full bg-rose-500/40 animate-pulse-ring" />
              <span className="absolute inset-0 rounded-full bg-rose-500/30 animate-pulse-ring" style={{ animationDelay: '0.4s' }} />
            </>
          )}
          <button
            onClick={isRecording ? stopRecording : startRecording}
            disabled={loading || disabled}
            className={`relative w-24 h-24 rounded-full flex items-center justify-center transition-all duration-300 ${
              isRecording
                ? 'bg-gradient-to-br from-rose-500 to-pink-600 shadow-glow-pink'
                : 'bg-gradient-to-br from-violet-500 via-fuchsia-500 to-cyan-400 shadow-glow hover:scale-110'
            } disabled:opacity-50`}
          >
            {isRecording ? (
              <MicOff className="w-9 h-9 text-white" />
            ) : (
              <Mic className="w-9 h-9 text-white" />
            )}
          </button>
        </div>
      </div>

      {/* Waveform */}
      <div className="flex items-center justify-center gap-1.5 h-12 mb-6">
        {isRecording
          ? Array.from({ length: 12 }).map((_, i) => (
              <span key={i} className="waveform-bar" style={{ animationDelay: `${i * 0.08}s` }} />
            ))
          : Array.from({ length: 12 }).map((_, i) => (
              <span key={i} className="w-1 h-1.5 rounded-full bg-white/20" />
            ))}
      </div>

      {/* Transcript */}
      {transcript && (
        <div className="rounded-2xl bg-white/5 border border-white/10 p-4 mb-6 max-h-40 overflow-y-auto">
          <p className="text-sm text-slate-200 leading-relaxed">{transcript}</p>
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center justify-end gap-2">
        {transcript && (
          <Button variant="ghost" size="sm" onClick={handleReset}>
            <RotateCcw className="w-4 h-4" />
            Reset
          </Button>
        )}
        <Button onClick={handleSubmit} loading={loading} disabled={!transcript.trim() || disabled} size="md">
          <Send className="w-4 h-4" />
          Submit
        </Button>
      </div>
    </div>
  );
}
