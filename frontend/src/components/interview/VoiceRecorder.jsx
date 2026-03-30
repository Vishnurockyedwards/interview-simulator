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
    if (!SpeechRecognition) {
      setIsSupported(false);
      return;
    }

    const recognition = new SpeechRecognition();
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.lang = 'en-US';

    recognition.onresult = (event) => {
      let finalTranscript = '';
      let interimTranscript = '';
      for (let i = 0; i < event.results.length; i++) {
        const result = event.results[i];
        if (result.isFinal) {
          finalTranscript += result[0].transcript;
        } else {
          interimTranscript += result[0].transcript;
        }
      }
      setTranscript(finalTranscript + interimTranscript);
    };

    recognition.onerror = (event) => {
      console.error('Speech recognition error:', event.error);
      if (event.error !== 'no-speech') {
        setIsRecording(false);
      }
    };

    recognition.onend = () => {
      setIsRecording(false);
    };

    recognitionRef.current = recognition;

    return () => {
      recognition.abort();
    };
  }, []);

  const startRecording = useCallback(() => {
    if (!recognitionRef.current) return;
    setTranscript('');
    try {
      recognitionRef.current.start();
      setIsRecording(true);
    } catch {
      // already started
    }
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

  const handleReset = () => {
    setTranscript('');
    if (isRecording) stopRecording();
  };

  if (!isSupported) {
    return (
      <div className="glass-card p-6 text-center">
        <MicOff className="w-8 h-8 text-gray-400 mx-auto mb-3" />
        <p className="text-gray-500 dark:text-gray-400 text-sm">
          Speech recognition is not supported in your browser.
          <br />
          Try using Chrome or Edge.
        </p>
      </div>
    );
  }

  return (
    <div className="glass-card p-6 animate-fade-in">
      <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-4">
        Voice Answer
      </label>

      {/* Waveform visualization */}
      <div className="flex items-center justify-center gap-1 h-12 mb-4">
        {isRecording ? (
          Array.from({ length: 8 }).map((_, i) => (
            <div key={i} className="waveform-bar" />
          ))
        ) : (
          <div className="text-sm text-gray-400 dark:text-gray-500">
            {transcript ? 'Recording complete' : 'Press the mic to start recording'}
          </div>
        )}
      </div>

      {/* Record button */}
      <div className="flex justify-center mb-4">
        <button
          onClick={isRecording ? stopRecording : startRecording}
          disabled={loading || disabled}
          className={`p-5 rounded-full transition-all duration-300 ${
            isRecording
              ? 'bg-red-500 hover:bg-red-600 shadow-lg shadow-red-500/40 animate-pulse-slow'
              : 'bg-primary-500 hover:bg-primary-600 shadow-lg shadow-primary-500/30'
          } text-white disabled:opacity-50`}
        >
          {isRecording ? (
            <MicOff className="w-6 h-6" />
          ) : (
            <Mic className="w-6 h-6" />
          )}
        </button>
      </div>

      {/* Transcript display */}
      {transcript && (
        <div className="bg-gray-50 dark:bg-gray-800/50 rounded-xl p-4 mb-4 max-h-40 overflow-y-auto">
          <p className="text-sm text-gray-700 dark:text-gray-300 leading-relaxed">
            {transcript}
          </p>
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center justify-end gap-2">
        {transcript && (
          <Button variant="ghost" size="sm" onClick={handleReset}>
            <RotateCcw className="w-4 h-4 mr-1" />
            Reset
          </Button>
        )}
        <Button
          onClick={handleSubmit}
          loading={loading}
          disabled={!transcript.trim() || disabled}
          size="md"
        >
          <Send className="w-4 h-4 mr-2" />
          Submit Voice Answer
        </Button>
      </div>
    </div>
  );
}
