import React, { useState, useEffect } from 'react';
import { Course, ExamSession, ExamResult, ExamHistoryItem } from '../types';
import * as api from '../api';
import {
  GraduationCap,
  Clock,
  AlertCircle,
  CheckCircle2,
  XCircle,
  Flag,
  Lightbulb,
  ArrowRight,
  ArrowLeft,
  RotateCcw,
  BookOpen,
  Award,
  ChevronRight,
  History
} from 'lucide-react';

interface ExamSimulatorViewProps {
  courses: Course[];
  onOpenNotebookTopic?: (topicId: string) => void;
  onOpenMistakes?: () => void;
  onExamSubmitted?: () => void;
}

export const ExamSimulatorView: React.FC<ExamSimulatorViewProps> = ({
  courses,
  onOpenNotebookTopic,
  onOpenMistakes,
  onExamSubmitted
}) => {
  // Mode: 'setup' | 'in_exam' | 'results'
  const [mode, setMode] = useState<'setup' | 'in_exam' | 'results'>('setup');
  const [history, setHistory] = useState<ExamHistoryItem[]>([]);
  const [historyLoading, setHistoryLoading] = useState<boolean>(false);

  // Setup state
  const [selectedCourseId, setSelectedCourseId] = useState<string>('all');
  const [examMode, setExamMode] = useState<'cbt' | 'written'>('cbt');
  const [questionCount, setQuestionCount] = useState<number>(30);
  const [durationMinutes, setDurationMinutes] = useState<number>(30);
  const [isGenerating, setIsGenerating] = useState<boolean>(false);

  // Active exam state
  const [examSession, setExamSession] = useState<ExamSession | null>(null);
  const [currentQuestionIdx, setCurrentQuestionIdx] = useState<number>(0);
  const [answers, setAnswers] = useState<Record<string, string>>({}); // { question_id: user_answer }
  const [flagged, setFlagged] = useState<Record<string, boolean>>({}); // { question_id: true }
  const [hintsRemaining, setHintsRemaining] = useState<number>(3);
  const [usedHints, setUsedHints] = useState<Record<string, string>>({});
  const [eliminatedOptions, setEliminatedOptions] = useState<Record<string, string[]>>({});
  const [secondsRemaining, setSecondsRemaining] = useState<number>(1800);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [showConfirmModal, setShowConfirmModal] = useState<boolean>(false);

  // Results state
  const [examResult, setExamResult] = useState<ExamResult | null>(null);
  const [filterResultType, setFilterResultType] = useState<'all' | 'incorrect' | 'correct'>('all');

  // Load history on mount
  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      setHistoryLoading(true);
      const data = await api.fetchExamHistory();
      setHistory(data);
    } catch (e) {
      console.error('Failed to load exam history', e);
    } finally {
      setHistoryLoading(false);
    }
  };

  // Timer countdown effect
  useEffect(() => {
    if (mode !== 'in_exam') return;

    const timer = setInterval(() => {
      setSecondsRemaining(prev => {
        if (prev <= 1) {
          clearInterval(timer);
          handleAutoSubmit();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(timer);
  }, [mode, examSession, answers]);

  const handleStartExam = async () => {
    try {
      setIsGenerating(true);
      const session = await api.generateMockExam(selectedCourseId, questionCount, durationMinutes, examMode);
      if (!session.questions || session.questions.length === 0) {
        alert('No questions found for the selected course and mode.');
        return;
      }
      setExamSession(session);
      setSecondsRemaining(session.duration_minutes * 60);
      setAnswers({});
      setFlagged({});
      setHintsRemaining(3);
      setUsedHints({});
      setEliminatedOptions({});
      setCurrentQuestionIdx(0);
      setMode('in_exam');
    } catch (e) {
      console.error('Failed to generate mock exam', e);
      alert('Failed to generate mock exam. Please try again.');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleSelectOption = (questionId: string, optionText: string) => {
    setAnswers(prev => ({
      ...prev,
      [questionId]: optionText
    }));
  };

  const handleClearChoice = (questionId: string) => {
    setAnswers(prev => {
      const next = { ...prev };
      delete next[questionId];
      return next;
    });
  };

  const handleToggleFlag = (questionId: string) => {
    setFlagged(prev => ({
      ...prev,
      [questionId]: !prev[questionId]
    }));
  };

  const handleUseHint = (q: any) => {
    if (usedHints[q.id] || hintsRemaining <= 0) return;

    let hintText = `Focus Area: ${q.topic_title || 'Core Radiography'}.`;
    if (q.options && q.options.length >= 3) {
      const wrongOpts = q.options.filter(
        (opt: string) =>
          opt.trim().toLowerCase() !== (q.correct_answer || '').trim().toLowerCase() &&
          opt.slice(0, 2).toLowerCase() !== (q.correct_answer || '').slice(0, 2).toLowerCase()
      );
      const eliminated = wrongOpts.slice(0, 2);
      setEliminatedOptions(prev => ({ ...prev, [q.id]: eliminated }));
      const expWords = (q.explanation || '').split('. ')[0];
      hintText = expWords
        ? `2 incorrect options eliminated. Clue: ${expWords.slice(0, 120)}${expWords.length > 120 ? '...' : ''}`
        : `2 incorrect options have been eliminated for you. Compare the remaining choices carefully.`;
    } else if (q.marking_rubric && q.marking_rubric.length > 0) {
      hintText = `Marking Point Hint: Ensure you explain — ${q.marking_rubric[0]}`;
    } else if (q.explanation) {
      hintText = `Key Concept Clue: ${q.explanation.slice(0, 140)}...`;
    }

    setUsedHints(prev => ({ ...prev, [q.id]: hintText }));
    setHintsRemaining(prev => Math.max(0, prev - 1));
  };

  const handleAutoSubmit = async () => {
    alert('Time has expired! Submitting your examination now...');
    await performSubmission();
  };

  const performSubmission = async () => {
    if (!examSession) return;
    try {
      setIsSubmitting(true);
      const formattedAnswers = examSession.questions.map(q => ({
        question_id: q.id,
        user_answer: answers[q.id] || ''
      }));
      const flaggedIds = Object.keys(flagged).filter(k => flagged[k]);

      const res = await api.submitMockExam(
        examSession.course_id,
        `${examSession.course_code} Examination Simulation`,
        examSession.duration_minutes,
        formattedAnswers,
        flaggedIds
      );

      setExamResult(res);
      setMode('results');
      setShowConfirmModal(false);
      loadHistory();
      onExamSubmitted?.();
    } catch (e) {
      console.error('Failed to submit exam', e);
      alert('Error submitting exam. Please try again.');
    } finally {
      setIsSubmitting(false);
    }
  };

  const formatTime = (secs: number) => {
    const m = Math.floor(secs / 60);
    const s = secs % 60;
    return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
  };

  // Grade classification helper
  const getGradeInfo = (percentage: number) => {
    if (percentage >= 70) return { label: 'First Class Honours (Distinction)', color: 'text-emerald-700 bg-emerald-50 border-emerald-300' };
    if (percentage >= 60) return { label: 'Second Class Upper (Credit)', color: 'text-blue-700 bg-blue-50 border-blue-300' };
    if (percentage >= 50) return { label: 'Second Class Lower (Merit)', color: 'text-amber-700 bg-amber-50 border-amber-300' };
    if (percentage >= 45) return { label: 'Pass', color: 'text-orange-700 bg-orange-50 border-orange-300' };
    return { label: 'Fail / Resit Required', color: 'text-rose-700 bg-rose-50 border-rose-300' };
  };

  // ==========================================
  // VIEW 1: SETUP SCREEN
  // ==========================================
  if (mode === 'setup') {
    return (
      <div className="max-w-5xl mx-auto py-8 px-4 space-y-8">
        {/* Banner */}
        <div className="bg-[#FAF6EE] p-6 sm:p-8 rounded-2xl border border-[#E2D9C8] shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
          <div className="space-y-2 max-w-2xl">
            <div className="inline-flex items-center px-3 py-1 bg-[#8B5A2B]/10 text-[#8B5A2B] rounded-full text-xs font-bold uppercase tracking-wider">
              <span>CBT Examination Hall</span>
            </div>
            <h1 className="font-handwriting text-3xl sm:text-4xl font-bold text-ink-black">
              Medical Radiography CBT Simulator
            </h1>
            <p className="text-sm text-ink-pencil font-sans leading-relaxed">
              Test your knowledge under timed university examination conditions. Real past questions with lecturer mnemonics, automated negative marking diagnostic, and instant weak topic identification.
            </p>
          </div>

          <div className="bg-white p-4 rounded-xl border border-[#E2D9C8] shadow-xs text-center min-w-[160px]">
            <div className="text-2xl font-bold text-[#8B5A2B]">{history.length}</div>
            <div className="text-xs text-ink-pencil font-medium">Mock Exams Taken</div>
          </div>
        </div>

        {/* Configuration Card */}
        <div className="bg-white p-6 sm:p-8 rounded-2xl border border-[#E2D9C8] shadow-sm space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[#E2D9C8] pb-3">
            <h2 className="text-lg font-bold text-ink-black font-sans">
              <span>Configure Examination Session</span>
            </h2>

            {/* Paper Type Toggle */}
            <div className="flex items-center gap-1.5 p-1 bg-[#FAF6EE] rounded-xl border border-[#CBD5E1]">
              <button
                type="button"
                onClick={() => {
                  setExamMode('cbt');
                  setQuestionCount(30);
                  setDurationMinutes(30);
                }}
                className={`px-3 py-1 text-xs font-bold rounded-lg transition ${
                  examMode === 'cbt'
                    ? 'bg-[#8B5A2B] text-white shadow-xs'
                    : 'text-ink-pencil hover:text-ink-black'
                }`}
              >
                Paper I (CBT MCQs)
              </button>
              <button
                type="button"
                onClick={() => {
                  setExamMode('written');
                  setQuestionCount(3);
                  setDurationMinutes(45);
                }}
                className={`px-3 py-1 text-xs font-bold rounded-lg transition ${
                  examMode === 'written'
                    ? 'bg-[#8B5A2B] text-white shadow-xs'
                    : 'text-ink-pencil hover:text-ink-black'
                }`}
              >
                Paper II (Theory & Essay)
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            {/* Course Selector */}
            <div className="space-y-2">
              <label className="text-xs font-bold text-ink-pencil uppercase tracking-wider block">
                Target Course
              </label>
              <select
                value={selectedCourseId}
                onChange={e => setSelectedCourseId(e.target.value)}
                className="w-full px-3.5 py-2.5 bg-[#FAF6EE] border border-[#CBD5E1] rounded-xl text-sm font-medium text-ink-black focus:outline-none focus:ring-2 focus:ring-[#8B5A2B]"
              >
                <option value="all">Comprehensive (All Courses Mock)</option>
                {courses.filter(c => c.id !== 'course_all').map(c => (
                  <option key={c.id} value={c.id}>
                    {c.code} — {c.title}
                  </option>
                ))}
              </select>
            </div>

            {/* Question Count */}
            <div className="space-y-2">
              <label className="text-xs font-bold text-ink-pencil uppercase tracking-wider block">
                Number of Questions
              </label>
              <div className="grid grid-cols-4 gap-2">
                {(examMode === 'cbt' ? [10, 30, 50, 100] : [2, 3, 5, 8]).map(cnt => (
                  <button
                    key={cnt}
                    type="button"
                    onClick={() => setQuestionCount(cnt)}
                    className={`py-2 text-xs font-bold rounded-xl border transition ${
                      questionCount === cnt
                        ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                        : 'bg-[#FAF6EE] text-ink-black border-[#CBD5E1] hover:bg-[#F4EEE0]'
                    }`}
                  >
                    {cnt} Qs
                  </button>
                ))}
              </div>
            </div>

            {/* Duration */}
            <div className="space-y-2">
              <label className="text-xs font-bold text-ink-pencil uppercase tracking-wider block">
                Time Limit
              </label>
              <div className="grid grid-cols-4 gap-2">
                {(examMode === 'cbt' ? [15, 30, 45, 60] : [30, 45, 60, 90]).map(mins => (
                  <button
                    key={mins}
                    type="button"
                    onClick={() => setDurationMinutes(mins)}
                    className={`py-2 text-xs font-bold rounded-xl border transition ${
                      durationMinutes === mins
                        ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                        : 'bg-[#FAF6EE] text-ink-black border-[#CBD5E1] hover:bg-[#F4EEE0]'
                    }`}
                  >
                    {mins}m
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Action Row */}
          <div className="pt-4 flex flex-col sm:flex-row items-center justify-between gap-4 border-t border-[#F4EEE0]">
            <div className="text-xs text-ink-pencil">
              ⚡ Timer begins immediately upon entering the examination hall.
            </div>

            <button
              onClick={handleStartExam}
              disabled={isGenerating}
              className="w-full sm:w-auto px-8 py-3 bg-[#8B5A2B] hover:bg-[#704214] text-white font-bold text-sm rounded-xl shadow-md transition flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
            >
              {isGenerating ? (
                <>
                  <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                  <span>Preparing Examination Paper...</span>
                </>
              ) : (
                <>
                  <GraduationCap className="w-5 h-5" />
                  <span>Enter Examination Hall</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* History Table */}
        <div className="bg-white p-6 rounded-2xl border border-[#E2D9C8] shadow-sm space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-bold text-ink-black uppercase tracking-wider flex items-center gap-2">
              <History className="w-4 h-4 text-[#8B5A2B]" />
              <span>Past Examination Attempts ({history.length})</span>
            </h3>
          </div>

          {historyLoading ? (
            <div className="text-center py-8 text-xs text-ink-pencil">Loading history...</div>
          ) : history.length === 0 ? (
            <div className="text-center py-8 text-xs text-ink-pencil border border-dashed border-[#E2D9C8] rounded-xl">
              No examination attempts recorded yet. Take your first mock exam above!
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-[#E2D9C8] text-ink-pencil">
                    <th className="py-2.5 px-3">Date</th>
                    <th className="py-2.5 px-3">Course / Title</th>
                    <th className="py-2.5 px-3">Score</th>
                    <th className="py-2.5 px-3">Percentage</th>
                    <th className="py-2.5 px-3">Status</th>
                    <th className="py-2.5 px-3">Weak Areas</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[#F4EEE0]">
                  {history.map(item => {
                    const grade = getGradeInfo(item.percentage);
                    return (
                      <tr key={item.id} className="hover:bg-[#FAF6EE]/50">
                        <td className="py-3 px-3 text-ink-pencil whitespace-nowrap">
                          {new Date(item.completed_at).toLocaleDateString()}
                        </td>
                        <td className="py-3 px-3 font-semibold text-ink-black">
                          {item.course_code}: {item.title}
                        </td>
                        <td className="py-3 px-3 font-bold text-ink-black">
                          {item.score} / {item.total_questions}
                        </td>
                        <td className="py-3 px-3 font-bold">
                          <span className={`px-2 py-0.5 rounded-md border text-[11px] font-bold ${grade.color}`}>
                            {item.percentage}%
                          </span>
                        </td>
                        <td className="py-3 px-3">
                          {item.passed ? (
                            <span className="text-emerald-700 font-bold flex items-center gap-1">
                              <CheckCircle2 className="w-3.5 h-3.5" /> Passed
                            </span>
                          ) : (
                            <span className="text-rose-700 font-bold flex items-center gap-1">
                              <XCircle className="w-3.5 h-3.5" /> Failed
                            </span>
                          )}
                        </td>
                        <td className="py-3 px-3 text-ink-pencil max-w-xs truncate">
                          {item.weak_topics && item.weak_topics.length > 0 ? (
                            item.weak_topics.join(', ')
                          ) : (
                            <span className="text-emerald-600">None detected</span>
                          )}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>
    );
  }

  // ==========================================
  // VIEW 2: IN-EXAM CBT HALL
  // ==========================================
  if (mode === 'in_exam' && examSession) {
    const totalQ = examSession.questions.length;
    const currentQ = examSession.questions[currentQuestionIdx];
    const answeredCount = Object.keys(answers).length;
    const flaggedCount = Object.values(flagged).filter(Boolean).length;
    const isCurrentFlagged = !!flagged[currentQ.id];
    const currentAnswer = answers[currentQ.id];

    // Timer urgency classes
    const isUrgent = secondsRemaining < 300; // Under 5 minutes
    const isCritical = secondsRemaining < 120; // Under 2 minutes

    return (
      <div className="min-h-screen bg-[#F7F4EC] flex flex-col">
        {/* Top Sticky Header */}
        <header className="sticky top-0 z-30 bg-[#FAF6EE] border-b border-[#E2D9C8] px-4 py-3 shadow-xs">
          <div className="max-w-6xl mx-auto flex items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <span className="px-2.5 py-1 bg-[#8B5A2B] text-white text-xs font-bold rounded-lg uppercase tracking-wider">
                {examSession.course_code}
              </span>
              <div>
                <h2 className="text-xs sm:text-sm font-bold text-ink-black truncate max-w-xs sm:max-w-md">
                  {examSession.course_title}
                </h2>
                <div className="text-[11px] text-ink-pencil">
                  Question {currentQuestionIdx + 1} of {totalQ} • {answeredCount} answered
                </div>
              </div>
            </div>

            {/* Timer & Submit */}
            <div className="flex items-center gap-3">
              <div
                className={`px-3 py-1.5 rounded-xl border flex items-center gap-2 font-mono text-sm sm:text-base font-bold transition ${
                  isCritical
                    ? 'bg-rose-100 text-rose-700 border-rose-300 animate-pulse'
                    : isUrgent
                    ? 'bg-amber-100 text-amber-700 border-amber-300'
                    : 'bg-white text-ink-black border-[#CBD5E1]'
                }`}
              >
                <Clock className="w-4 h-4" />
                <span>{formatTime(secondsRemaining)}</span>
              </div>

              <button
                onClick={() => setShowConfirmModal(true)}
                className="px-4 py-2 bg-ink-red hover:bg-[#8A2424] text-white text-xs sm:text-sm font-bold rounded-xl shadow-xs transition"
              >
                Submit Exam
              </button>
            </div>
          </div>
        </header>

        {/* Main Exam Content Layout */}
        <main className="max-w-6xl mx-auto w-full p-4 sm:p-6 flex-1 grid grid-cols-1 lg:grid-cols-4 gap-6 items-start">
          {/* Left Panel: Question Matrix Navigator */}
          <aside className="bg-white p-4 sm:p-5 rounded-2xl border border-[#E2D9C8] shadow-sm lg:col-span-1 space-y-4">
            <div className="flex items-center justify-between border-b border-[#F4EEE0] pb-2">
              <h3 className="text-xs font-bold text-ink-pencil uppercase tracking-wider">
                Question Palette
              </h3>
              <span className="text-xs font-semibold text-[#8B5A2B]">
                {answeredCount}/{totalQ} Done
              </span>
            </div>

            {/* Palette Grid */}
            <div className="grid grid-cols-5 gap-2 max-h-72 overflow-y-auto pr-1">
              {examSession.questions.map((q, idx) => {
                const isAnswered = !!answers[q.id];
                const isQFlagged = !!flagged[q.id];
                const isCurrent = idx === currentQuestionIdx;

                let btnClass = 'bg-[#FAF6EE] text-ink-black border-[#E2D9C8] hover:bg-[#F4EEE0]';
                if (isAnswered) {
                  btnClass = 'bg-emerald-600 text-white border-emerald-600 font-bold';
                }
                if (isQFlagged) {
                  btnClass = 'bg-amber-500 text-white border-amber-500 font-bold';
                }
                if (isCurrent) {
                  btnClass += ' ring-2 ring-[#8B5A2B] ring-offset-2';
                }

                return (
                  <button
                    key={q.id}
                    onClick={() => setCurrentQuestionIdx(idx)}
                    className={`h-9 rounded-lg border text-xs font-medium transition flex items-center justify-center relative ${btnClass}`}
                  >
                    <span>{idx + 1}</span>
                    {isQFlagged && (
                      <Flag className="w-2.5 h-2.5 absolute top-1 right-1 fill-white" />
                    )}
                  </button>
                );
              })}
            </div>

            {/* Legend */}
            <div className="border-t border-[#F4EEE0] pt-3 grid grid-cols-2 gap-2 text-[10px] text-ink-pencil">
              <div className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded bg-emerald-600 inline-block" />
                <span>Answered</span>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded bg-amber-500 inline-block" />
                <span>Flagged</span>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded bg-[#FAF6EE] border border-[#CBD5E1] inline-block" />
                <span>Unattempted</span>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="w-3 h-3 rounded ring-2 ring-[#8B5A2B] inline-block" />
                <span>Current</span>
              </div>
            </div>
          </aside>

          {/* Right Area: Main Question Card */}
          <div className="bg-white p-6 sm:p-8 rounded-2xl border border-[#E2D9C8] shadow-sm lg:col-span-3 space-y-6 flex flex-col justify-between min-h-[500px]">
            <div className="space-y-6">
              {/* Question Header, 3 Hints & Flag Toggle */}
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#F4EEE0] pb-3">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold px-2 py-0.5 rounded bg-[#FAF6EE] text-[#8B5A2B] border border-[#E2D9C8]">
                    Q{currentQuestionIdx + 1} of {totalQ}
                  </span>
                  <span className="text-xs text-ink-pencil font-medium truncate max-w-[200px]">
                    {(currentQ as any).topic_title || currentQ.topic_id || 'Core Radiography'}
                  </span>
                </div>

                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => handleUseHint(currentQ)}
                    disabled={!!usedHints[currentQ.id] || hintsRemaining <= 0}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold border transition cursor-pointer disabled:opacity-40 ${
                      usedHints[currentQ.id]
                        ? 'bg-amber-50 text-amber-800 border-amber-300'
                        : 'bg-white text-ink-black border-[#CBD5E1] hover:bg-[#FAF6EE]'
                    }`}
                    title="Use 1 of 3 hints to eliminate 2 wrong choices or reveal a clue"
                  >
                    <Lightbulb className="w-3.5 h-3.5 text-amber-600" />
                    <span>{usedHints[currentQ.id] ? 'Hint Used' : `Hint (${hintsRemaining} left)`}</span>
                  </button>

                  <button
                    type="button"
                    onClick={() => handleToggleFlag(currentQ.id)}
                    className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold border transition cursor-pointer ${
                      isCurrentFlagged
                        ? 'bg-amber-100 text-amber-800 border-amber-300'
                        : 'bg-white text-ink-pencil border-[#CBD5E1] hover:text-ink-black'
                    }`}
                    title="Flagged questions are saved to My Mistakes for later resolution"
                  >
                    <Flag className={`w-3.5 h-3.5 ${isCurrentFlagged ? 'fill-amber-600 text-amber-600' : ''}`} />
                    <span>{isCurrentFlagged ? 'Flagged' : 'Flag'}</span>
                  </button>
                </div>
              </div>

              {/* Question Text */}
              <div className="text-base sm:text-lg font-serif text-ink-black leading-relaxed font-medium whitespace-pre-wrap">
                {currentQ.question_text}
              </div>

              {/* Active Hint Box */}
              {usedHints[currentQ.id] && (
                <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 text-xs text-amber-950 font-sans flex items-start gap-2">
                  <Lightbulb className="w-4 h-4 text-amber-700 shrink-0 mt-0.5" />
                  <div>
                    <span className="font-bold">Hint: </span>
                    <span>{usedHints[currentQ.id]}</span>
                  </div>
                </div>
              )}

              {/* Options List */}
              <div className="space-y-3 pt-2">
                {currentQ.options && currentQ.options.length > 0 ? (
                  currentQ.options.map((opt, oIdx) => {
                    const isSelected = currentAnswer === opt;
                    const isEliminated = (eliminatedOptions[currentQ.id] || []).includes(opt);
                    return (
                      <label
                        key={oIdx}
                        onClick={() => {
                          if (!isEliminated) handleSelectOption(currentQ.id, opt);
                        }}
                        className={`w-full p-4 rounded-xl border flex items-center gap-3.5 transition ${
                          isEliminated
                            ? 'opacity-35 line-through bg-stone-100 border-stone-200 cursor-not-allowed'
                            : isSelected
                            ? 'bg-[#8B5A2B]/10 border-[#8B5A2B] text-ink-black font-semibold shadow-xs cursor-pointer'
                            : 'bg-[#FAF6EE]/50 border-[#E2D9C8] text-ink-pencil hover:bg-[#FAF6EE] hover:text-ink-black cursor-pointer'
                        }`}
                      >
                        <div
                          className={`w-5 h-5 rounded-full border-2 flex items-center justify-center shrink-0 ${
                            isSelected ? 'border-[#8B5A2B] bg-[#8B5A2B]' : 'border-[#CBD5E1] bg-white'
                          }`}
                        >
                          {isSelected && <div className="w-2 h-2 rounded-full bg-white" />}
                        </div>
                        <span className="text-xs sm:text-sm">{opt}</span>
                      </label>
                    );
                  })
                ) : (
                  <div className="space-y-2">
                    <label className="text-xs text-ink-pencil font-medium">Your Written / Theory Answer:</label>
                    <textarea
                      value={currentAnswer || ''}
                      onChange={e => handleSelectOption(currentQ.id, e.target.value)}
                      placeholder="Type your response here..."
                      rows={5}
                      className="w-full p-3 bg-[#FAF6EE] border border-[#CBD5E1] rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-[#8B5A2B]"
                    />
                  </div>
                )}
              </div>
            </div>

            {/* Bottom Controls */}
            <div className="pt-6 border-t border-[#F4EEE0] flex items-center justify-between gap-3">
              <button
                onClick={() => handleClearChoice(currentQ.id)}
                disabled={!currentAnswer}
                className="text-xs text-ink-pencil hover:text-ink-red font-medium transition disabled:opacity-30 disabled:hover:text-ink-pencil"
              >
                Clear Selection
              </button>

              <div className="flex items-center gap-2">
                <button
                  onClick={() => setCurrentQuestionIdx(prev => Math.max(0, prev - 1))}
                  disabled={currentQuestionIdx === 0}
                  className="px-4 py-2 rounded-xl border border-[#CBD5E1] bg-white text-ink-black text-xs font-bold hover:bg-[#FAF6EE] transition disabled:opacity-30 flex items-center gap-1.5"
                >
                  <ArrowLeft className="w-4 h-4" />
                  <span>Previous</span>
                </button>

                {currentQuestionIdx < totalQ - 1 ? (
                  <button
                    onClick={() => setCurrentQuestionIdx(prev => Math.min(totalQ - 1, prev + 1))}
                    className="px-5 py-2 rounded-xl bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold transition flex items-center gap-1.5"
                  >
                    <span>Next</span>
                    <ArrowRight className="w-4 h-4" />
                  </button>
                ) : (
                  <button
                    onClick={() => setShowConfirmModal(true)}
                    className="px-5 py-2 rounded-xl bg-ink-red hover:bg-[#8A2424] text-white text-xs font-bold transition"
                  >
                    Finish & Submit
                  </button>
                )}
              </div>
            </div>
          </div>
        </main>

        {/* Confirmation Modal */}
        {showConfirmModal && (
          <div className="fixed inset-0 z-50 bg-black/50 backdrop-blur-xs flex items-center justify-center p-4">
            <div className="bg-white rounded-2xl max-w-md w-full p-6 space-y-5 border border-[#E2D9C8] shadow-2xl">
              <div className="flex items-center gap-3 text-ink-red">
                <AlertCircle className="w-6 h-6 shrink-0" />
                <h3 className="text-base font-bold text-ink-black font-sans">
                  Submit Examination Paper?
                </h3>
              </div>

              <div className="space-y-2 text-xs text-ink-pencil">
                <div className="bg-[#FAF6EE] p-3 rounded-xl space-y-1">
                  <div className="flex justify-between">
                    <span>Total Questions:</span>
                    <span className="font-bold text-ink-black">{totalQ}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Questions Answered:</span>
                    <span className="font-bold text-emerald-700">{answeredCount}</span>
                  </div>
                  <div className="flex justify-between">
                    <span>Unanswered Questions:</span>
                    <span className={`font-bold ${totalQ - answeredCount > 0 ? 'text-rose-600' : 'text-ink-black'}`}>
                      {totalQ - answeredCount}
                    </span>
                  </div>
                  <div className="flex justify-between">
                    <span>Flagged for Review:</span>
                    <span className="font-bold text-amber-600">{flaggedCount}</span>
                  </div>
                </div>

                {totalQ - answeredCount > 0 && (
                  <p className="text-rose-600 font-medium">
                    ⚠️ You still have {totalQ - answeredCount} unanswered question(s). Unanswered questions will receive zero marks.
                  </p>
                )}
              </div>

              <div className="flex items-center justify-end gap-3 pt-2">
                <button
                  onClick={() => setShowConfirmModal(false)}
                  className="px-4 py-2 border border-[#CBD5E1] rounded-xl text-xs font-bold text-ink-black hover:bg-[#FAF6EE]"
                >
                  Return to Paper
                </button>
                <button
                  onClick={performSubmission}
                  disabled={isSubmitting}
                  className="px-5 py-2 bg-ink-red hover:bg-[#8A2424] text-white text-xs font-bold rounded-xl shadow-xs transition"
                >
                  {isSubmitting ? 'Evaluating...' : 'Yes, Submit Now'}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    );
  }

  // ==========================================
  // VIEW 3: RESULTS & DIAGNOSTIC REPORT
  // ==========================================
  if (mode === 'results' && examResult) {
    const grade = getGradeInfo(examResult.percentage);
    const filteredResults = examResult.results.filter(r => {
      if (filterResultType === 'correct') return r.is_correct;
      if (filterResultType === 'incorrect') return !r.is_correct;
      return true;
    });

    return (
      <div className="max-w-5xl mx-auto py-8 px-4 space-y-8">
        {/* Results Header Card */}
        <div className="bg-[#FAF6EE] p-6 sm:p-8 rounded-2xl border border-[#E2D9C8] shadow-sm space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
            <div>
              <div className="text-xs font-bold text-ink-pencil uppercase tracking-wider">
                Official Examination Slip
              </div>
              <h1 className="font-handwriting text-3xl sm:text-4xl font-bold text-ink-black">
                Examination Performance Breakdown
              </h1>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={() => setMode('setup')}
                className="px-4 py-2 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-xl shadow-xs transition flex items-center gap-1.5"
              >
                <RotateCcw className="w-4 h-4" />
                <span>Take Another Mock Exam</span>
              </button>
            </div>
          </div>

          {/* Score & Classification Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="bg-white p-5 rounded-xl border border-[#E2D9C8] text-center space-y-1">
              <div className="text-xs text-ink-pencil font-medium uppercase tracking-wider">Score Achieved</div>
              <div className="text-3xl font-extrabold text-[#8B5A2B]">
                {examResult.score} <span className="text-sm font-normal text-ink-pencil">/ {examResult.total_questions}</span>
              </div>
              <div className="text-xs font-bold text-ink-black">{examResult.percentage}% Final Grade</div>
            </div>

            <div className="bg-white p-5 rounded-xl border border-[#E2D9C8] text-center space-y-1 sm:col-span-2 flex flex-col justify-center">
              <div className="text-xs text-ink-pencil font-medium uppercase tracking-wider">Academic Classification</div>
              <div className={`text-base sm:text-lg font-bold px-3 py-1 rounded-lg border inline-block mx-auto ${grade.color}`}>
                {grade.label}
              </div>
              <div className="text-[11px] text-ink-pencil">
                {examResult.passed ? '✅ Passed Nigerian University Radiography Benchmark' : '❌ Needs revision to meet passing standard (50%)'}
              </div>
            </div>
          </div>

          {/* Weak Areas Diagnostic */}
          {examResult.weak_topics && examResult.weak_topics.length > 0 && (
            <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 space-y-2">
              <div className="flex items-center gap-2 text-rose-800 text-xs font-bold uppercase tracking-wider">
                <AlertCircle className="w-4 h-4" />
                <span>Diagnostic Weak Areas Identified (&lt;60% Accuracy)</span>
              </div>
              <p className="text-xs text-rose-900 leading-relaxed">
                Your performance in the following areas requires urgent reinforcement before your examinations:
              </p>
              <div className="flex flex-wrap gap-2 pt-1">
                {examResult.weak_topics.map((t, idx) => (
                  <span
                    key={idx}
                    className="px-2.5 py-1 bg-white text-rose-800 border border-rose-300 rounded-lg text-xs font-semibold"
                  >
                    {t}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Auto Mistake Notebook Notification */}
          <div className="p-3.5 rounded-xl bg-amber-50 border border-amber-200 flex items-center justify-between gap-3 text-xs text-amber-900">
            <div className="flex items-center gap-2">
              <Award className="w-4 h-4 text-amber-700 shrink-0" />
              <span>
                All incorrect and flagged questions were automatically saved to your <b>My Mistakes</b> tab so you can review and resolve them later.
              </span>
            </div>
            {onOpenMistakes && (
              <button
                onClick={onOpenMistakes}
                className="px-3 py-1 bg-amber-200 hover:bg-amber-300 text-amber-900 font-bold rounded-lg shrink-0 transition"
              >
                View Mistakes
              </button>
            )}
          </div>
        </div>

        {/* Detailed Question Review */}
        <div className="bg-white p-6 sm:p-8 rounded-2xl border border-[#E2D9C8] shadow-sm space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-[#F4EEE0] pb-4">
            <h2 className="text-base font-bold text-ink-black uppercase tracking-wider flex items-center gap-2">
              <BookOpen className="w-4 h-4 text-[#8B5A2B]" />
              <span>Question-by-Question Academic Review ({examResult.results.length})</span>
            </h2>

            {/* Filter buttons */}
            <div className="flex items-center gap-1.5">
              {(['all', 'incorrect', 'correct'] as const).map(flt => (
                <button
                  key={flt}
                  onClick={() => setFilterResultType(flt)}
                  className={`px-3 py-1 text-xs font-bold rounded-lg border capitalize transition ${
                    filterResultType === flt
                      ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                      : 'bg-[#FAF6EE] text-ink-pencil border-[#CBD5E1] hover:text-ink-black'
                  }`}
                >
                  {flt}
                </button>
              ))}
            </div>
          </div>

          {/* Results List */}
          <div className="space-y-4">
            {filteredResults.map((r, idx) => {
              return (
                <div
                  key={r.question_id || idx}
                  className={`p-4 sm:p-5 rounded-xl border space-y-3 ${
                    r.is_correct ? 'bg-emerald-50/30 border-emerald-200' : 'bg-rose-50/40 border-rose-200'
                  }`}
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold px-2 py-0.5 rounded bg-white border border-[#CBD5E1] text-ink-black">
                        #{idx + 1}
                      </span>
                      <span className="text-xs text-ink-pencil font-medium">
                        {r.topic_title}
                      </span>
                    </div>

                    <div className="flex items-center gap-1 text-xs font-bold">
                      {r.is_correct ? (
                        <span className="text-emerald-700 flex items-center gap-1">
                          <CheckCircle2 className="w-4 h-4" /> Correct (+1.0)
                        </span>
                      ) : (
                        <span className="text-rose-700 flex items-center gap-1">
                          <XCircle className="w-4 h-4" /> Incorrect (0.0)
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Question Text */}
                  {r.question_text && (
                    <div className="text-sm font-medium text-ink-black font-serif">
                      {r.question_text}
                    </div>
                  )}

                  {/* Answer Comparison */}
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1 text-xs">
                    <div className="p-3 bg-white rounded-lg border border-[#E2D9C8]">
                      <div className="text-[10px] text-ink-pencil uppercase font-semibold">Your Answer</div>
                      <div className={`mt-0.5 font-bold whitespace-pre-wrap ${r.is_correct ? 'text-emerald-700' : 'text-rose-700'}`}>
                        {r.user_answer || '(No answer provided)'}
                      </div>
                    </div>

                    <div className="p-3 bg-white rounded-lg border border-[#E2D9C8]">
                      <div className="text-[10px] text-ink-pencil uppercase font-semibold">Model / Correct Answer</div>
                      <div className="mt-0.5 font-bold text-emerald-800 whitespace-pre-wrap">
                        {r.correct_answer}
                      </div>
                    </div>
                  </div>

                  {/* Official University Marking Scheme Rubric */}
                  {r.marking_rubric && r.marking_rubric.length > 0 && (
                    <div className="p-3.5 bg-amber-50/70 border border-amber-200 rounded-lg text-xs space-y-2">
                      <div className="flex items-center gap-1.5 font-bold text-amber-900 uppercase tracking-wider text-[10px]">
                        <span>University Marking Scheme &amp; Allocation</span>
                      </div>
                      <ul className="space-y-1.5 pl-4 list-disc text-amber-950 font-sans text-xs">
                        {r.marking_rubric.map((point, pIdx) => (
                          <li key={pIdx} className="leading-relaxed">
                            {point}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Explanation */}
                  {r.explanation && (
                    <div className="p-3 bg-[#FAF6EE] rounded-lg border border-[#E2D9C8] text-xs text-ink-black space-y-1">
                      <div className="text-[10px] font-bold text-[#8B5A2B] uppercase tracking-wider">
                        Explanation
                      </div>
                      <div className="leading-relaxed font-sans">{r.explanation}</div>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </div>
    );
  }

  return null;
};
