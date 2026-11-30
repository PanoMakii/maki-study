import React, { useState, useEffect, useRef } from 'react';
import { SpotterSession, SpotterStation, SpotterSubmitResult } from '../types';
import * as api from '../api';
import { Timer, Bell, BellOff, ArrowRight, ArrowLeft, CheckCircle2, XCircle, RotateCcw, Maximize2, Award, BookOpen, Volume2, VolumeX, Eye } from 'lucide-react';

interface SpotterStationsViewProps {
  onOpenAtlas?: () => void;
}

export const SpotterStationsView: React.FC<SpotterStationsViewProps> = ({ onOpenAtlas }) => {
  const [session, setSession] = useState<SpotterSession | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [stationLimit, setStationLimit] = useState<number>(10);
  const [currentIndex, setCurrentIndex] = useState<number>(0);
  const [userAnswers, setUserAnswers] = useState<Record<string, string>>({});
  const [freeTextMode, setFreeTextMode] = useState<boolean>(false);
  const [soundEnabled, setSoundEnabled] = useState<boolean>(true);
  const [secondsRemaining, setSecondsRemaining] = useState<number>(60);
  const [timerActive, setTimerActive] = useState<boolean>(false);
  const [autoAdvance, setAutoAdvance] = useState<boolean>(true);
  const [submissionResult, setSubmissionResult] = useState<SpotterSubmitResult | null>(null);
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [zoomImage, setZoomImage] = useState<string | null>(null);

  const audioCtxRef = useRef<AudioContext | null>(null);

  // Play synthetic bell ring via Web Audio API
  const playBellSound = () => {
    if (!soundEnabled) return;
    try {
      const AudioCtx = window.AudioContext || (window as any).webkitAudioContext;
      if (!AudioCtx) return;
      if (!audioCtxRef.current || audioCtxRef.current.state === 'suspended') {
        audioCtxRef.current = new AudioCtx();
      }
      const ctx = audioCtxRef.current;
      if (ctx.state === 'suspended') {
        ctx.resume();
      }

      const now = ctx.currentTime;
      // High bell strike
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = 'sine';
      osc.frequency.setValueAtTime(880, now); // A5
      osc.frequency.exponentialRampToValueAtTime(440, now + 1.2);

      gain.gain.setValueAtTime(0.3, now);
      gain.gain.exponentialRampToValueAtTime(0.001, now + 1.2);

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start(now);
      osc.stop(now + 1.2);
    } catch {
      // Audio might be blocked until user interaction
    }
  };

  // Start Session
  const handleStartSpotters = async () => {
    setLoading(true);
    setSubmissionResult(null);
    setUserAnswers({});
    setCurrentIndex(0);
    try {
      const sess = await api.fetchSpotters(stationLimit);
      setSession(sess);
      setSecondsRemaining(sess.station_duration_seconds || 60);
      setTimerActive(true);
      playBellSound();
    } catch (e) {
      console.error('Failed to load spotters', e);
    } finally {
      setLoading(false);
    }
  };

  // Timer Tick per Station
  useEffect(() => {
    if (!timerActive || !session || submissionResult) return;

    const interval = setInterval(() => {
      setSecondsRemaining(prev => {
        if (prev <= 1) {
          playBellSound();
          if (autoAdvance) {
            if (currentIndex < session.stations.length - 1) {
              setCurrentIndex(c => c + 1);
              return session.station_duration_seconds || 60;
            } else {
              setTimerActive(false);
              return 0;
            }
          }
          return 0;
        }
        return prev - 1;
      });
    }, 1000);

    return () => clearInterval(interval);
  }, [timerActive, session, currentIndex, autoAdvance, submissionResult]);

  // Reset timer on station change
  const handleGoToStation = (idx: number) => {
    if (!session) return;
    setCurrentIndex(idx);
    setSecondsRemaining(session.station_duration_seconds || 60);
    playBellSound();
  };

  // Handle Answer Selection
  const handleSelectAnswer = (ans: string) => {
    if (!session) return;
    const currentStation = session.stations[currentIndex];
    setUserAnswers(prev => ({
      ...prev,
      [currentStation.diagram_id]: ans
    }));
  };

  // Keyboard navigation for MCQ (1, 2, 3, 4)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (!session || submissionResult || freeTextMode) return;
      const currentStation = session.stations[currentIndex];
      if (!currentStation) return;

      if (['1', '2', '3', '4'].includes(e.key)) {
        const optionIdx = parseInt(e.key) - 1;
        if (currentStation.options[optionIdx]) {
          handleSelectAnswer(currentStation.options[optionIdx]);
        }
      } else if (e.key === 'ArrowRight' && currentIndex < session.stations.length - 1) {
        handleGoToStation(currentIndex + 1);
      } else if (e.key === 'ArrowLeft' && currentIndex > 0) {
        handleGoToStation(currentIndex - 1);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [session, currentIndex, freeTextMode, submissionResult]);

  // Submit Exam
  const handleSubmitExam = async () => {
    if (!session) return;
    setIsSubmitting(true);
    setTimerActive(false);
    try {
      const answersList = session.stations.map(st => ({
        diagram_id: st.diagram_id,
        user_answer: userAnswers[st.diagram_id] || ''
      }));
      const res = await api.submitSpotters(answersList);
      setSubmissionResult(res);
      playBellSound();
    } catch (e) {
      console.error('Failed to submit spotter exam', e);
    } finally {
      setIsSubmitting(false);
    }
  };

  // Screen 1: Start Screen
  if (!session && !submissionResult) {
    return (
      <div className="max-w-4xl mx-auto py-8 px-4 space-y-6">
        <div className="bg-[#FAF6EE] p-8 rounded-3xl border border-[#E2D9C8] space-y-6 shadow-xs">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#E2D9C8] pb-6">
            <div className="space-y-1">
              <div className="inline-flex items-center gap-2 text-xs font-bold text-[#8B5A2B] bg-[#EFE6D5] px-3 py-1 rounded-full uppercase tracking-wider">
                <Timer className="w-3.5 h-3.5" />
                <span>60s Bell-Ringer Mode</span>
              </div>
              <h2 className="font-handwriting text-3xl sm:text-4xl font-bold text-ink-black">
                Clinical Radiography & Anatomy Spotter Stations
              </h2>
              <p className="text-xs sm:text-sm text-ink-pencil font-sans max-w-xl">
                Simulate authentic university practical examinations. Exactly 60 seconds per station to identify anatomical structures, radiographic projections, and physiological processes under examination conditions.
              </p>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setSoundEnabled(!soundEnabled)}
                className={`p-2.5 rounded-xl border transition ${
                  soundEnabled
                    ? 'bg-amber-100/70 border-amber-300 text-amber-900'
                    : 'bg-stone-100 border-stone-200 text-stone-400'
                }`}
                title={soundEnabled ? 'Bell chime audio enabled' : 'Bell chime muted'}
              >
                {soundEnabled ? <Volume2 className="w-4 h-4" /> : <VolumeX className="w-4 h-4" />}
              </button>
            </div>
          </div>

          {/* Configuration Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="bg-white p-4 rounded-xl border border-[#CBD5E1] space-y-2">
              <label className="text-xs font-bold text-ink-pencil uppercase tracking-wider">Number of Stations</label>
              <div className="flex gap-2">
                {[5, 10, 15].map(n => (
                  <button
                    key={n}
                    onClick={() => setStationLimit(n)}
                    className={`flex-1 py-1.5 rounded-lg text-xs font-bold transition border ${
                      stationLimit === n
                        ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                        : 'bg-[#FAF6EE] text-ink-pencil border-[#E2D9C8] hover:text-ink-black'
                    }`}
                  >
                    {n}
                  </button>
                ))}
              </div>
            </div>

            <div className="bg-white p-4 rounded-xl border border-[#CBD5E1] space-y-2">
              <label className="text-xs font-bold text-ink-pencil uppercase tracking-wider">Response Mode</label>
              <div className="flex gap-2">
                <button
                  onClick={() => setFreeTextMode(false)}
                  className={`flex-1 py-1.5 rounded-lg text-xs font-bold transition border ${
                    !freeTextMode
                      ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                      : 'bg-[#FAF6EE] text-ink-pencil border-[#E2D9C8] hover:text-ink-black'
                  }`}
                >
                  4-Choice MCQ
                </button>
                <button
                  onClick={() => setFreeTextMode(true)}
                  className={`flex-1 py-1.5 rounded-lg text-xs font-bold transition border ${
                    freeTextMode
                      ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                      : 'bg-[#FAF6EE] text-ink-pencil border-[#E2D9C8] hover:text-ink-black'
                  }`}
                >
                  Written Typing
                </button>
              </div>
            </div>

            <div className="bg-white p-4 rounded-xl border border-[#CBD5E1] space-y-2">
              <label className="text-xs font-bold text-ink-pencil uppercase tracking-wider">Station Flow</label>
              <button
                onClick={() => setAutoAdvance(!autoAdvance)}
                className={`w-full py-1.5 px-3 rounded-lg text-xs font-bold transition border flex items-center justify-between ${
                  autoAdvance
                    ? 'bg-emerald-50 text-emerald-800 border-emerald-300'
                    : 'bg-[#FAF6EE] text-ink-pencil border-[#E2D9C8]'
                }`}
              >
                <span>Auto-Advance at 0s</span>
                <span className="text-[10px] uppercase font-mono">{autoAdvance ? 'ON' : 'OFF'}</span>
              </button>
            </div>
          </div>

          {/* Start Action */}
          <div className="pt-2 flex flex-col sm:flex-row items-center justify-between gap-4">
            <div className="text-xs text-ink-pencil font-serif italic">
              💡 Tip: In real exams, bell rings every 60s. Stay focused on key landmark features!
            </div>
            <button
              onClick={handleStartSpotters}
              disabled={loading}
              className="w-full sm:w-auto px-6 py-3 rounded-xl bg-[#8B5A2B] text-white font-bold text-sm hover:bg-[#724820] shadow-sm transition flex items-center justify-center gap-2 cursor-pointer"
            >
              <Bell className="w-4 h-4 animate-bounce" />
              <span>{loading ? 'Preparing Stations...' : 'Ring Bell & Begin Spotters'}</span>
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Screen 2: Station Results Scorecard
  if (submissionResult) {
    return (
      <div className="max-w-4xl mx-auto py-8 px-4 space-y-6">
        <div className="bg-[#FAF6EE] p-8 rounded-3xl border border-[#E2D9C8] space-y-6 shadow-xs">
          {/* Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-[#E2D9C8] pb-6">
            <div className="space-y-1">
              <div className="inline-flex items-center gap-1.5 text-xs font-bold text-[#8B5A2B] bg-[#EFE6D5] px-3 py-1 rounded-full uppercase tracking-wider">
                <Award className="w-3.5 h-3.5" />
                <span>Station Scorecard</span>
              </div>
              <h2 className="font-handwriting text-3xl font-bold text-ink-black">
                Spotter Bell-Ringer Results
              </h2>
            </div>
            <div className="text-right">
              <div className="text-3xl font-bold font-mono text-ink-black">
                {submissionResult.score} / {submissionResult.total_stations}
              </div>
              <div className={`text-xs font-bold uppercase tracking-wider ${
                submissionResult.percentage >= 70 ? 'text-emerald-700' :
                submissionResult.percentage >= 60 ? 'text-blue-700' :
                submissionResult.percentage >= 50 ? 'text-amber-700' : 'text-rose-700'
              }`}>
                {submissionResult.percentage}% • {submissionResult.grade_classification}
              </div>
            </div>
          </div>

          {/* Action Bar */}
          <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-[#CBD5E1]">
            <span className="text-xs text-ink-pencil font-sans">
              Review every station below with clinical identification notes.
            </span>
            <div className="flex gap-2">
              {onOpenAtlas && (
                <button
                  onClick={onOpenAtlas}
                  className="px-3 py-1.5 rounded-lg border border-[#CBD5E1] text-xs font-bold text-ink-pencil hover:text-ink-black transition flex items-center gap-1.5"
                >
                  <Eye className="w-3.5 h-3.5 text-[#8B5A2B]" />
                  <span>Open Atlas</span>
                </button>
              )}
              <button
                onClick={handleStartSpotters}
                className="px-4 py-1.5 rounded-lg bg-[#8B5A2B] text-white text-xs font-bold hover:bg-[#724820] transition flex items-center gap-1.5"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>New Spotter Exam</span>
              </button>
            </div>
          </div>

          {/* Station breakdown list */}
          <div className="space-y-4">
            {submissionResult.results.map((res, i) => (
              <div
                key={res.diagram_id || i}
                className={`p-4 rounded-2xl border transition bg-white ${
                  res.is_correct ? 'border-emerald-200' : 'border-rose-200'
                }`}
              >
                <div className="flex flex-col md:flex-row gap-4 items-start">
                  {/* Thumbnail */}
                  <div
                    onClick={() => setZoomImage(res.image_url)}
                    className="w-full md:w-44 h-32 bg-stone-100 rounded-xl overflow-hidden border border-[#E2D9C8] relative group cursor-pointer flex-shrink-0"
                  >
                    <img
                      src={res.image_url}
                      alt={res.title}
                      className="w-full h-full object-contain p-1 group-hover:scale-105 transition"
                    />
                    <div className="absolute inset-0 bg-black/20 opacity-0 group-hover:opacity-100 flex items-center justify-center transition text-white">
                      <Maximize2 className="w-4 h-4" />
                    </div>
                  </div>

                  {/* Details */}
                  <div className="flex-1 space-y-2">
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <span className="font-mono text-xs font-bold bg-[#EFE6D5] px-2 py-0.5 rounded text-[#8B5A2B]">
                          Station {i + 1}
                        </span>
                        <span className="text-xs font-bold text-ink-black">
                          {res.course_code}
                        </span>
                      </div>
                      <div className="flex items-center gap-1 text-xs font-bold">
                        {res.is_correct ? (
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

                    <div className="text-sm font-semibold text-ink-black">
                      Target Landmark: <span className="font-serif italic text-[#8B5A2B]">{res.correct_answer}</span>
                    </div>

                    <div className="text-xs space-y-1">
                      <div className="text-ink-pencil">
                        Your Answer: <span className={`font-semibold ${res.is_correct ? 'text-emerald-700' : 'text-rose-700'}`}>
                          {res.user_answer || '(No response recorded)'}
                        </span>
                      </div>
                      {res.clinical_significance && (
                        <div className="p-2.5 bg-[#FAF6EE] rounded-lg border border-[#E2D9C8] text-xs text-ink-pencil font-sans">
                          <strong className="text-ink-black">Clinical & Anatomical Significance:</strong> {res.clinical_significance}
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    );
  }

  // Screen 3: Live Active Station View
  const currentStation = session?.stations[currentIndex];
  const progressRatio = secondsRemaining / (session?.station_duration_seconds || 60);

  return (
    <div className="max-w-4xl mx-auto py-6 px-4 space-y-4">
      {/* Top Station Status & Bell Countdown Bar */}
      <div className="bg-[#FAF6EE] p-4 rounded-2xl border border-[#E2D9C8] flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xs">
        {/* Left: Station info */}
        <div className="flex items-center gap-3">
          <div className="font-mono text-xs font-bold bg-[#8B5A2B] text-white px-3 py-1 rounded-lg">
            Station {currentIndex + 1} / {session?.stations.length}
          </div>
          <div>
            <div className="text-xs font-bold text-ink-black">
              {currentStation?.course_code} • {currentStation?.diagram_type.replace('_', ' ').toUpperCase()}
            </div>
            <div className="text-[11px] text-ink-pencil">
              {Object.keys(userAnswers).length} of {session?.stations.length} answered
            </div>
          </div>
        </div>

        {/* Right: 60s Countdown Timer */}
        <div className="flex items-center gap-3">
          <button
            onClick={() => setTimerActive(!timerActive)}
            className={`px-3 py-1 rounded-lg text-xs font-bold border transition ${
              timerActive
                ? 'bg-amber-50 text-amber-900 border-amber-300'
                : 'bg-emerald-50 text-emerald-900 border-emerald-300'
            }`}
          >
            {timerActive ? 'Pause' : 'Resume'}
          </button>

          <div className="flex items-center gap-2">
            <Timer className={`w-4 h-4 ${secondsRemaining <= 10 ? 'text-rose-600 animate-pulse' : 'text-[#8B5A2B]'}`} />
            <div className={`font-mono text-lg font-bold ${
              secondsRemaining <= 10 ? 'text-rose-600 animate-pulse' :
              secondsRemaining <= 25 ? 'text-amber-600' : 'text-emerald-700'
            }`}>
              {String(Math.floor(secondsRemaining / 60)).padStart(2, '0')}:
              {String(secondsRemaining % 60).padStart(2, '0')}
            </div>
          </div>

          <button
            onClick={() => setSoundEnabled(!soundEnabled)}
            className="p-1.5 rounded-lg text-ink-pencil hover:text-ink-black transition"
            title="Toggle bell sound"
          >
            {soundEnabled ? <Volume2 className="w-4 h-4 text-[#8B5A2B]" /> : <VolumeX className="w-4 h-4" />}
          </button>
        </div>
      </div>

      {/* Countdown Progress Line */}
      <div className="w-full bg-[#E2D9C8] h-1.5 rounded-full overflow-hidden">
        <div
          className={`h-full transition-all duration-1000 ${
            secondsRemaining <= 10 ? 'bg-rose-500' :
            secondsRemaining <= 25 ? 'bg-amber-500' : 'bg-[#8B5A2B]'
          }`}
          style={{ width: `${progressRatio * 100}%` }}
        />
      </div>

      {/* Main Station Workstation */}
      {currentStation && (
        <div className="bg-[#FAF6EE] p-6 rounded-3xl border border-[#E2D9C8] space-y-6 shadow-xs">
          {/* Prompt banner */}
          <div className="border-b border-[#E2D9C8] pb-4">
            <h3 className="font-handwriting text-2xl font-bold text-ink-black">
              {currentStation.prompt}
            </h3>
            <p className="text-xs text-ink-pencil font-sans">
              Carefully examine arrows, contrast patterns, or anatomical borders shown in the image below.
            </p>
          </div>

          {/* Diagram Display with Zoom */}
          <div className="relative bg-white p-3 rounded-2xl border border-[#CBD5E1] flex items-center justify-center min-h-[300px] max-h-[460px] overflow-hidden group">
            <img
              src={currentStation.image_url}
              alt="Practical Spotter"
              className="max-h-[420px] max-w-full object-contain rounded-lg"
            />
            <button
              onClick={() => setZoomImage(currentStation.image_url)}
              className="absolute top-4 right-4 bg-white/90 hover:bg-white text-ink-black p-2 rounded-xl shadow-md border border-[#E2D9C8] transition flex items-center gap-1.5 text-xs font-semibold cursor-pointer"
            >
              <Maximize2 className="w-3.5 h-3.5 text-[#8B5A2B]" />
              <span className="hidden sm:inline">Inspect High-Res</span>
            </button>
          </div>

          {/* Answer Input Section */}
          <div className="space-y-3">
            <label className="text-xs font-bold text-ink-pencil uppercase tracking-wider block">
              {freeTextMode ? 'Enter Precise Identification:' : 'Select Correct Identity (Use Keys 1 - 4):'}
            </label>

            {!freeTextMode ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                {currentStation.options.map((opt, oIdx) => {
                  const isSelected = userAnswers[currentStation.diagram_id] === opt;
                  return (
                    <button
                      key={oIdx}
                      onClick={() => handleSelectAnswer(opt)}
                      className={`p-4 rounded-xl border text-left transition flex items-start gap-3 cursor-pointer ${
                        isSelected
                          ? 'bg-[#8B5A2B] text-white border-[#8B5A2B] shadow-xs'
                          : 'bg-white text-ink-black border-[#CBD5E1] hover:border-[#8B5A2B] hover:bg-[#FAF6EE]'
                      }`}
                    >
                      <span className={`w-6 h-6 rounded-md flex items-center justify-center text-xs font-mono font-bold flex-shrink-0 ${
                        isSelected ? 'bg-white text-[#8B5A2B]' : 'bg-[#EFE6D5] text-[#8B5A2B]'
                      }`}>
                        {oIdx + 1}
                      </span>
                      <span className="text-xs sm:text-sm font-medium leading-relaxed">
                        {opt}
                      </span>
                    </button>
                  );
                })}
              </div>
            ) : (
              <div className="space-y-2">
                <input
                  type="text"
                  placeholder="e.g. Coronoid process of ulna, P-A projection, Foramen magnum..."
                  value={userAnswers[currentStation.diagram_id] || ''}
                  onChange={e => handleSelectAnswer(e.target.value)}
                  className="w-full p-3.5 rounded-xl border border-[#CBD5E1] bg-white text-sm font-sans text-ink-black focus:outline-none focus:ring-2 focus:ring-[#8B5A2B]"
                />
              </div>
            )}
          </div>

          {/* Navigation & Submission Footer */}
          <div className="pt-4 border-t border-[#E2D9C8] flex items-center justify-between gap-4">
            <button
              onClick={() => handleGoToStation(Math.max(0, currentIndex - 1))}
              disabled={currentIndex === 0}
              className="px-4 py-2 rounded-xl border border-[#CBD5E1] bg-white text-xs font-bold text-ink-pencil hover:text-ink-black disabled:opacity-40 transition flex items-center gap-1.5 cursor-pointer"
            >
              <ArrowLeft className="w-3.5 h-3.5" />
              <span>Previous Station</span>
            </button>

            {/* Station jump pills */}
            <div className="hidden md:flex items-center gap-1.5">
              {session.stations.map((st, idx) => {
                const isAns = Boolean(userAnswers[st.diagram_id]);
                const isCurr = idx === currentIndex;
                return (
                  <button
                    key={idx}
                    onClick={() => handleGoToStation(idx)}
                    className={`w-7 h-7 rounded-lg text-xs font-mono font-bold transition border ${
                      isCurr
                        ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                        : isAns
                        ? 'bg-emerald-100 text-emerald-800 border-emerald-300'
                        : 'bg-white text-ink-pencil border-[#CBD5E1] hover:text-ink-black'
                    }`}
                  >
                    {idx + 1}
                  </button>
                );
              })}
            </div>

            {currentIndex < session.stations.length - 1 ? (
              <button
                onClick={() => handleGoToStation(currentIndex + 1)}
                className="px-5 py-2.5 rounded-xl bg-[#8B5A2B] text-white text-xs font-bold hover:bg-[#724820] transition flex items-center gap-1.5 cursor-pointer"
              >
                <span>Next Station</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            ) : (
              <button
                onClick={handleSubmitExam}
                disabled={isSubmitting}
                className="px-6 py-2.5 rounded-xl bg-emerald-700 text-white text-xs font-bold hover:bg-emerald-800 transition flex items-center gap-1.5 cursor-pointer shadow-xs"
              >
                <CheckCircle2 className="w-4 h-4" />
                <span>{isSubmitting ? 'Grading...' : 'Finish & Grade Spotters'}</span>
              </button>
            )}
          </div>
        </div>
      )}

      {/* Lightbox Zoom Modal */}
      {zoomImage && (
        <div
          onClick={() => setZoomImage(null)}
          className="fixed inset-0 z-50 bg-black/85 flex items-center justify-center p-4 backdrop-blur-xs cursor-zoom-out"
        >
          <div className="max-w-4xl max-h-[90vh] bg-white p-2 rounded-2xl overflow-hidden shadow-2xl">
            <img
              src={zoomImage}
              alt="High-Res Zoom"
              className="max-h-[85vh] max-w-full object-contain mx-auto"
            />
          </div>
        </div>
      )}
    </div>
  );
};