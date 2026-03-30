import { useState, useCallback, useRef } from 'react';
import interviewService from '../services/interviewService';
import toast from 'react-hot-toast';

const STAGES = {
  SETUP: 'setup',
  IN_PROGRESS: 'in_progress',
  SUBMITTING: 'submitting',
  COMPLETED: 'completed',
};

export function useInterview() {
  const [stage, setStage] = useState(STAGES.SETUP);
  const [interview, setInterview] = useState(null);
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [questionIndex, setQuestionIndex] = useState(0);
  const [answers, setAnswers] = useState([]);
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const startTimeRef = useRef(null);

  const startInterview = useCallback(async (config) => {
    setLoading(true);
    setError(null);
    try {
      const data = await interviewService.createInterview(config);
      setInterview(data.interview || data);
      const questions = data.interview?.questions || data.questions || [];
      if (questions.length > 0) {
        setCurrentQuestion(questions[0]);
      }
      setQuestionIndex(0);
      setAnswers([]);
      setStage(STAGES.IN_PROGRESS);
      startTimeRef.current = Date.now();
      toast.success('Interview started! Good luck!');
      return data;
    } catch (err) {
      const msg = err.message || 'Failed to start interview';
      setError(msg);
      toast.error(msg);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  const submitAnswer = useCallback(
    async (answerText) => {
      if (!interview) return;
      setLoading(true);
      setError(null);
      try {
        const interviewId = interview._id || interview.id;
        const data = await interviewService.submitAnswer(interviewId, {
          questionIndex,
          answer: answerText,
          questionId: currentQuestion?._id || currentQuestion?.id,
        });

        const newAnswer = {
          questionIndex,
          answer: answerText,
          feedback: data.feedback,
          score: data.score,
        };
        setAnswers((prev) => [...prev, newAnswer]);

        const questions = interview.questions || [];
        if (questionIndex + 1 < questions.length) {
          setQuestionIndex((prev) => prev + 1);
          setCurrentQuestion(questions[questionIndex + 1]);
        } else {
          // Last question — complete interview
          setStage(STAGES.SUBMITTING);
          const result = await interviewService.completeInterview(interviewId);
          setResults(result);
          setStage(STAGES.COMPLETED);
          toast.success('Interview completed!');
        }

        return data;
      } catch (err) {
        const msg = err.message || 'Failed to submit answer';
        setError(msg);
        toast.error(msg);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [interview, questionIndex, currentQuestion]
  );

  const submitVoiceAnswer = useCallback(
    async (transcript) => {
      if (!interview) return;
      setLoading(true);
      try {
        const interviewId = interview._id || interview.id;
        await interviewService.submitVoice(interviewId, {
          questionIndex,
          transcript,
          questionId: currentQuestion?._id || currentQuestion?.id,
        });
        // Treat as a regular answer submission
        return submitAnswer(transcript);
      } catch (err) {
        const msg = err.message || 'Failed to submit voice answer';
        setError(msg);
        toast.error(msg);
        throw err;
      } finally {
        setLoading(false);
      }
    },
    [interview, questionIndex, currentQuestion, submitAnswer]
  );

  const reset = useCallback(() => {
    setStage(STAGES.SETUP);
    setInterview(null);
    setCurrentQuestion(null);
    setQuestionIndex(0);
    setAnswers([]);
    setResults(null);
    setLoading(false);
    setError(null);
  }, []);

  return {
    stage,
    interview,
    currentQuestion,
    questionIndex,
    totalQuestions: interview?.questions?.length || 0,
    answers,
    results,
    loading,
    error,
    startInterview,
    submitAnswer,
    submitVoiceAnswer,
    reset,
    elapsedTime: startTimeRef.current ? Date.now() - startTimeRef.current : 0,
    STAGES,
  };
}
