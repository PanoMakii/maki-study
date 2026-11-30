import React, { useState, useEffect } from 'react';
import { Course, Flashcard, FlashcardStats } from '../types';
import * as api from '../api';
import {
  Layers,
  RotateCw,
  CheckCircle,
  Clock,
  Sparkles,
  BookOpen,
  ArrowRight,
  ArrowLeft,
  Filter,
  Award
} from 'lucide-react';

interface FlashcardsViewProps {
  courses: Course[];
  onOpenTopic: (topicId: string) => void;
}

export const FlashcardsView: React.FC<FlashcardsViewProps> = ({ courses, onOpenTopic }) => {
  const [cards, setCards] = useState<Flashcard[]>([]);
  const [stats, setStats] = useState<FlashcardStats | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [currentIndex, setCurrentIndex] = useState<number>(0);
  const [isFlipped, setIsFlipped] = useState<boolean>(false);
  const [selectedCourseId, setSelectedCourseId] = useState<string>('all');
  const [selectedBox, setSelectedBox] = useState<number | undefined>(undefined);
  const [isDueOnly, setIsDueOnly] = useState<boolean>(false);
  const [isReviewing, setIsReviewing] = useState<boolean>(false);

  useEffect(() => {
    loadDeck();
  }, [selectedCourseId, selectedBox, isDueOnly]);

  const loadDeck = async () => {
    try {
      setLoading(true);
      const [cardsData, statsData] = await Promise.all([
        api.fetchFlashcards(selectedCourseId, selectedBox, isDueOnly),
        api.fetchFlashcardStats()
      ]);
      setCards(cardsData);
      setStats(statsData);
      setCurrentIndex(0);
      setIsFlipped(false);
    } catch (e) {
      console.error('Failed to load flashcards', e);
    } finally {
      setLoading(false);
    }
  };

  const currentCard = cards[currentIndex];

  const handleFlip = () => {
    setIsFlipped(prev => !prev);
  };

  const handleRate = async (rating: 'again' | 'hard' | 'good' | 'easy') => {
    if (!currentCard || isReviewing) return;
    try {
      setIsReviewing(true);
      await api.reviewFlashcard(currentCard.id, rating);
      
      // Advance to next card
      if (currentIndex < cards.length - 1) {
        setIsFlipped(false);
        setTimeout(() => {
          setCurrentIndex(prev => prev + 1);
          setIsReviewing(false);
        }, 150);
      } else {
        // Deck finished, reload stats
        const updatedStats = await api.fetchFlashcardStats();
        setStats(updatedStats);
        setIsReviewing(false);
        setCurrentIndex(cards.length); // triggers completion screen
      }
    } catch (e) {
      console.error('Failed to submit review', e);
      setIsReviewing(false);
    }
  };

  // Keyboard shortcut listener
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;

      if (e.code === 'Space') {
        e.preventDefault();
        handleFlip();
      } else if (isFlipped) {
        if (e.key === '1') handleRate('again');
        if (e.key === '2') handleRate('hard');
        if (e.key === '3') handleRate('good');
        if (e.key === '4') handleRate('easy');
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isFlipped, currentCard, currentIndex, cards.length, isReviewing]);

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 space-y-6">
      {/* Header Banner */}
      <div className="bg-[#FAF6EE] p-6 sm:p-8 rounded-2xl border border-[#E2D9C8] shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
        <div className="space-y-2 max-w-xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-[#8B5A2B]/10 text-[#8B5A2B] rounded-full text-xs font-bold uppercase tracking-wider">
            <Layers className="w-4 h-4" />
            <span>Leitner Spaced Repetition Engine</span>
          </div>
          <h1 className="font-handwriting text-3xl sm:text-4xl font-bold text-ink-black">
            Active Recall Flashcards
          </h1>
          <p className="text-sm text-ink-pencil font-sans leading-relaxed">
            Consolidate memory hooks, clinical definitions, radiographic formulas, and mnemonics using spaced repetition.
          </p>
        </div>

        {stats && (
          <div className="bg-white p-4 rounded-xl border border-[#E2D9C8] shadow-xs text-center shrink-0 min-w-[150px]">
            <div className="text-2xl font-bold text-[#8B5A2B]">{stats.due_today}</div>
            <div className="text-xs text-ink-pencil font-medium">Cards Due Today</div>
          </div>
        )}
      </div>

      {/* Leitner Box Progression Strip */}
      {stats && (
        <div className="bg-white p-4 rounded-2xl border border-[#E2D9C8] shadow-xs space-y-2">
          <div className="flex items-center justify-between text-xs font-bold text-ink-black uppercase tracking-wider">
            <span>Leitner Memory Mastery Boxes</span>
            <span className="text-ink-pencil font-normal">{stats.total_cards} Total Flashcards</span>
          </div>

          <div className="grid grid-cols-5 gap-2 pt-1 text-center">
            {[1, 2, 3, 4, 5].map(boxNum => {
              const count = stats.box_counts[boxNum.toString()] || 0;
              const boxTitles = ['Learning', 'Review', 'Consolidating', 'Strong', 'Mastered'];
              const isSelected = selectedBox === boxNum;
              return (
                <button
                  key={boxNum}
                  onClick={() => setSelectedBox(isSelected ? undefined : boxNum)}
                  className={`p-2 rounded-xl border transition cursor-pointer ${
                    isSelected
                      ? 'bg-[#8B5A2B] text-white border-[#8B5A2B] shadow-xs'
                      : 'bg-[#FAF6EE] text-ink-black border-[#E2D9C8] hover:bg-[#F4EEE0]'
                  }`}
                >
                  <div className="text-[10px] font-semibold text-ink-pencil/90 uppercase truncate">
                    Box {boxNum} ({boxTitles[boxNum - 1]})
                  </div>
                  <div className="text-base sm:text-lg font-bold mt-0.5">{count}</div>
                </button>
              );
            })}
          </div>
        </div>
      )}

      {/* Filter Strip */}
      <div className="bg-white p-3.5 rounded-2xl border border-[#E2D9C8] shadow-xs flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 overflow-x-auto scrollbar-none">
          <button
            onClick={() => setSelectedCourseId('all')}
            className={`px-3 py-1.5 text-xs font-bold rounded-xl border transition whitespace-nowrap ${
              selectedCourseId === 'all'
                ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                : 'bg-[#FAF6EE] text-ink-black border-[#CBD5E1] hover:bg-[#F4EEE0]'
            }`}
          >
            All Courses
          </button>
          {courses.filter(c => c.id !== 'course_all').map(c => (
            <button
              key={c.id}
              onClick={() => setSelectedCourseId(c.id)}
              className={`px-3 py-1.5 text-xs font-bold rounded-xl border transition whitespace-nowrap ${
                selectedCourseId === c.id
                  ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                  : 'bg-[#FAF6EE] text-ink-black border-[#CBD5E1] hover:bg-[#F4EEE0]'
              }`}
            >
              {c.code}
            </button>
          ))}
        </div>

        <label className="flex items-center gap-2 cursor-pointer text-xs font-bold text-ink-black">
          <input
            type="checkbox"
            checked={isDueOnly}
            onChange={e => setIsDueOnly(e.target.checked)}
            className="w-4 h-4 text-[#8B5A2B] rounded border-[#CBD5E1] focus:ring-[#8B5A2B]"
          />
          <span>Show Due Only</span>
        </label>
      </div>

      {/* Main Flashcard Stage */}
      {loading ? (
        <div className="text-center py-20 text-xs text-ink-pencil">
          Loading flashcard deck...
        </div>
      ) : cards.length === 0 ? (
        <div className="bg-white p-12 rounded-2xl border border-dashed border-[#E2D9C8] text-center space-y-3">
          <div className="w-12 h-12 rounded-full bg-[#FAF6EE] text-[#8B5A2B] flex items-center justify-center mx-auto">
            <CheckCircle className="w-6 h-6 text-emerald-600" />
          </div>
          <h3 className="text-base font-bold text-ink-black font-sans">
            No Cards Due in this Filter!
          </h3>
          <p className="text-xs text-ink-pencil max-w-sm mx-auto">
            You are fully up to date with this category. Toggle off &quot;Show Due Only&quot; or choose another course to practice ahead.
          </p>
        </div>
      ) : currentIndex >= cards.length ? (
        <div className="bg-white p-12 rounded-2xl border border-[#E2D9C8] text-center space-y-4 shadow-sm">
          <div className="w-16 h-16 rounded-full bg-emerald-100 text-emerald-700 flex items-center justify-center mx-auto">
            <Award className="w-8 h-8" />
          </div>
          <h2 className="font-handwriting text-3xl font-bold text-ink-black">
            Session Completed!
          </h2>
          <p className="text-xs text-ink-pencil max-w-md mx-auto leading-relaxed">
            You reviewed {cards.length} flashcard{cards.length > 1 ? 's' : ''}. Spaced repetition schedules have been updated in your study profile.
          </p>
          <div className="pt-2">
            <button
              onClick={() => {
                setCurrentIndex(0);
                setIsFlipped(false);
              }}
              className="px-6 py-2.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-xl shadow-xs transition"
            >
              Restart Deck
            </button>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          {/* Progress Tracker */}
          <div className="flex items-center justify-between text-xs text-ink-pencil">
            <span className="font-semibold">
              Card {currentIndex + 1} of {cards.length}
            </span>
            <span>
              Box {currentCard.box} • Repetitions: {currentCard.repetitions}
            </span>
          </div>

          {/* Flashcard Component */}
          <div
            onClick={handleFlip}
            className="group relative w-full min-h-[380px] bg-white rounded-3xl border-2 border-[#E2D9C8] shadow-md hover:shadow-lg transition-all duration-300 p-8 sm:p-10 flex flex-col justify-between cursor-pointer select-none"
            style={{
              backgroundImage: 'radial-gradient(#E2D9C8 0.75px, transparent 0.75px)',
              backgroundSize: '16px 16px'
            }}
          >
            {/* Card Header */}
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <span
                  className="text-[10px] font-bold px-2 py-0.5 rounded text-white"
                  style={{ backgroundColor: currentCard.course_color || '#8B5A2B' }}
                >
                  {currentCard.course_code}
                </span>
                <span className="text-xs font-medium text-ink-pencil truncate max-w-xs">
                  {currentCard.topic_title}
                </span>
              </div>

              <div className="flex items-center gap-1.5 text-xs text-ink-pencil group-hover:text-ink-black transition">
                <RotateCw className="w-3.5 h-3.5" />
                <span className="text-[11px] font-semibold">{isFlipped ? 'Back' : 'Front (Tap to flip)'}</span>
              </div>
            </div>

            {/* Card Body */}
            <div className="py-6 flex flex-col justify-center items-center text-center space-y-4">
              {!isFlipped ? (
                /* FRONT OF CARD */
                <div className="space-y-4 max-w-xl animate-fade-in">
                  <div className="text-xs uppercase tracking-widest text-[#8B5A2B] font-bold">
                    Key Term &amp; Question
                  </div>
                  <h3 className="text-lg sm:text-2xl font-serif font-bold text-ink-black leading-relaxed">
                    {currentCard.front_term}
                  </h3>
                </div>
              ) : (
                /* BACK OF CARD */
                <div className="space-y-4 max-w-xl animate-fade-in text-left w-full">
                  <div className="text-xs uppercase tracking-widest text-emerald-700 font-bold">
                    <span>Model Answer &amp; Definition</span>
                  </div>

                  <div className="text-sm sm:text-base font-serif text-ink-black leading-relaxed whitespace-pre-line bg-[#FAF6EE]/80 p-4 rounded-2xl border border-[#E2D9C8]">
                    {currentCard.back_definition}
                  </div>

                  {currentCard.mnemonic_hint && (
                    <div className="p-3 bg-amber-50 rounded-xl border border-amber-200 text-xs text-amber-900">
                      <span className="font-bold">Mnemonic / Recall Hook: </span>
                      <span>{currentCard.mnemonic_hint}</span>
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Card Footer */}
            <div className="flex items-center justify-between text-[11px] text-ink-pencil border-t border-[#F4EEE0] pt-3">
              <span>{currentCard.source_reference || 'Past Exam Repository'}</span>
              <span className="hidden sm:inline text-ink-pencil/70">Press [Space] to flip card</span>
            </div>
          </div>

          {/* Rating Action Bar (Appears when flipped) */}
          {isFlipped ? (
            <div className="space-y-2 pt-2 animate-fade-in">
              <div className="text-center text-[11px] text-ink-pencil">
                Rate your recall difficulty to schedule the next review:
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                <button
                  onClick={() => handleRate('again')}
                  disabled={isReviewing}
                  className="py-3 px-4 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-800 border border-rose-300 font-bold text-xs transition flex flex-col items-center gap-0.5 shadow-xs cursor-pointer"
                >
                  <span>1. Again</span>
                  <span className="text-[10px] font-normal text-rose-600">&lt; 1 day (Reset)</span>
                </button>

                <button
                  onClick={() => handleRate('hard')}
                  disabled={isReviewing}
                  className="py-3 px-4 rounded-xl bg-amber-50 hover:bg-amber-100 text-amber-800 border border-amber-300 font-bold text-xs transition flex flex-col items-center gap-0.5 shadow-xs cursor-pointer"
                >
                  <span>2. Hard</span>
                  <span className="text-[10px] font-normal text-amber-600">+1-2 days</span>
                </button>

                <button
                  onClick={() => handleRate('good')}
                  disabled={isReviewing}
                  className="py-3 px-4 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-300 font-bold text-xs transition flex flex-col items-center gap-0.5 shadow-xs cursor-pointer"
                >
                  <span>3. Good</span>
                  <span className="text-[10px] font-normal text-emerald-600">+2-4 days</span>
                </button>

                <button
                  onClick={() => handleRate('easy')}
                  disabled={isReviewing}
                  className="py-3 px-4 rounded-xl bg-blue-50 hover:bg-blue-100 text-blue-800 border border-blue-300 font-bold text-xs transition flex flex-col items-center gap-0.5 shadow-xs cursor-pointer"
                >
                  <span>4. Easy</span>
                  <span className="text-[10px] font-normal text-blue-600">+4-7 days</span>
                </button>
              </div>
            </div>
          ) : (
            <div className="flex items-center justify-between pt-2">
              <button
                onClick={() => {
                  if (currentIndex > 0) {
                    setIsFlipped(false);
                    setCurrentIndex(prev => prev - 1);
                  }
                }}
                disabled={currentIndex === 0}
                className="px-4 py-2 border border-[#CBD5E1] bg-white rounded-xl text-xs font-bold text-ink-black hover:bg-[#FAF6EE] disabled:opacity-30 transition flex items-center gap-1.5"
              >
                <ArrowLeft className="w-4 h-4" />
                <span>Previous Card</span>
              </button>

              <button
                onClick={handleFlip}
                className="px-6 py-2.5 bg-[#8B5A2B] hover:bg-[#704214] text-white rounded-xl text-xs font-bold shadow-xs transition flex items-center gap-1.5 cursor-pointer"
              >
                <span>Reveal Answer</span>
                <ArrowRight className="w-4 h-4" />
              </button>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
