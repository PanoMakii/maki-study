import React, { useState, useEffect, useRef } from 'react';
import { SearchResult } from '../types';
import * as api from '../api';
import { Search, X, BookOpen, CheckSquare, Image, ArrowRight } from 'lucide-react';

interface SearchModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSelectTopic: (topicId: string) => void;
  onOpenDiagrams?: () => void;
}

export const SearchModal: React.FC<SearchModalProps> = ({
  isOpen,
  onClose,
  onSelectTopic,
  onOpenDiagrams
}) => {
  const [query, setQuery] = useState<string>('');
  const [results, setResults] = useState<SearchResult | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (isOpen) {
      setTimeout(() => inputRef.current?.focus(), 50);
    } else {
      setQuery('');
      setResults(null);
    }
  }, [isOpen]);

  useEffect(() => {
    if (!query.trim() || query.length < 2) {
      setResults(null);
      return;
    }

    const timer = setTimeout(async () => {
      try {
        setLoading(true);
        const data = await api.searchAcademic(query);
        setResults(data);
      } catch (e) {
        console.error('Search failed', e);
      } finally {
        setLoading(false);
      }
    }, 250);

    return () => clearTimeout(timer);
  }, [query]);

  // Keyboard shortcut for Esc
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-start justify-center p-4 pt-16 sm:pt-24">
      <div className="bg-white rounded-2xl max-w-2xl w-full border border-[#E2D9C8] shadow-2xl flex flex-col max-h-[80vh] overflow-hidden">
        {/* Search Input Bar */}
        <div className="p-4 bg-[#FAF6EE] border-b border-[#E2D9C8] flex items-center gap-3">
          <Search className="w-5 h-5 text-[#8B5A2B] shrink-0" />
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={e => setQuery(e.target.value)}
            placeholder="Search across 3,678 sections, 449 questions, & diagrams (e.g. sarcomere, erythropoiesis, x-ray)..."
            className="flex-1 bg-transparent text-sm font-medium text-ink-black focus:outline-none placeholder:text-ink-pencil/60"
          />
          {query && (
            <button
              onClick={() => setQuery('')}
              className="p-1 text-ink-pencil hover:text-ink-black rounded-md"
            >
              <X className="w-4 h-4" />
            </button>
          )}
          <button
            onClick={onClose}
            className="px-2 py-1 bg-[#EFE6D5] text-[11px] font-bold text-ink-pencil rounded-md hover:text-ink-black"
          >
            ESC
          </button>
        </div>

        {/* Results Container */}
        <div className="p-4 sm:p-5 overflow-y-auto space-y-6 flex-1">
          {loading && (
            <div className="text-center py-8 text-xs text-ink-pencil">
              Searching academic repository...
            </div>
          )}

          {!loading && !query && (
            <div className="text-center py-12 space-y-3">
              <div className="w-12 h-12 rounded-full bg-[#FAF6EE] text-[#8B5A2B] flex items-center justify-center mx-auto border border-[#E2D9C8]">
                <Search className="w-6 h-6" />
              </div>
              <div className="text-xs font-bold text-ink-black">Global Academic Concept Finder</div>
              <p className="text-[11px] text-ink-pencil max-w-sm mx-auto font-sans leading-relaxed">
                Type any medical keyword, anatomical structure, physiological pathway, or radiography concept to jump directly to lecture slides, questions, or diagrams.
              </p>
              <div className="flex flex-wrap justify-center gap-1.5 pt-2">
                {['Sarcomere', 'Erythropoiesis', 'Gametogenesis', 'Inverse square law', 'Cell membrane', 'Action potential'].map(k => (
                  <button
                    key={k}
                    onClick={() => setQuery(k)}
                    className="text-[10px] px-2.5 py-1 rounded-full bg-[#FAF6EE] hover:bg-[#EFE6D5] border border-[#CBD5E1] text-ink-pencil font-medium transition"
                  >
                    {k}
                  </button>
                ))}
              </div>
            </div>
          )}

          {!loading && query && results && results.total_matches === 0 && (
            <div className="text-center py-12 text-xs text-ink-pencil">
              No matching notes, questions, or diagrams found for &quot;{query}&quot;.
            </div>
          )}

          {!loading && results && results.total_matches > 0 && (
            <div className="space-y-6">
              {/* Category 1: Curriculum & Lecture Notes */}
              {results.sections && results.sections.length > 0 && (
                <div className="space-y-2">
                  <div className="text-[11px] font-bold text-ink-pencil uppercase tracking-wider flex items-center gap-1.5">
                    <BookOpen className="w-3.5 h-3.5 text-[#8B5A2B]" />
                    <span>Curriculum &amp; Lecture Notes ({results.sections.length})</span>
                  </div>

                  <div className="divide-y divide-[#F4EEE0] rounded-xl border border-[#E2D9C8] overflow-hidden bg-white">
                    {results.sections.map(sec => (
                      <div
                        key={sec.section_id}
                        onClick={() => {
                          onSelectTopic(sec.topic_id);
                          onClose();
                        }}
                        className="p-3.5 hover:bg-[#FAF6EE]/60 transition cursor-pointer flex items-center justify-between gap-3"
                      >
                        <div className="space-y-1">
                          <div className="flex items-center gap-2">
                            <span
                              className="text-[9px] font-bold px-1.5 py-0.2 rounded text-white"
                              style={{ backgroundColor: sec.course_color || '#8B5A2B' }}
                            >
                              {sec.course_code}
                            </span>
                            <span className="text-xs font-bold text-ink-black font-sans">
                              {sec.title}
                            </span>
                            <span className="text-[10px] text-ink-pencil">
                              • {sec.location}
                            </span>
                          </div>
                          <p className="text-[11px] text-ink-pencil font-serif leading-relaxed line-clamp-2">
                            {sec.snippet}
                          </p>
                        </div>
                        <ArrowRight className="w-4 h-4 text-ink-pencil shrink-0" />
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Category 2: Past Examination Questions */}
              {results.questions && results.questions.length > 0 && (
                <div className="space-y-2">
                  <div className="text-[11px] font-bold text-ink-pencil uppercase tracking-wider flex items-center gap-1.5">
                    <CheckSquare className="w-3.5 h-3.5 text-emerald-600" />
                    <span>Past Examination Questions ({results.questions.length})</span>
                  </div>

                  <div className="divide-y divide-[#F4EEE0] rounded-xl border border-[#E2D9C8] overflow-hidden bg-white">
                    {results.questions.map(q => (
                      <div
                        key={q.question_id}
                        onClick={() => {
                          onSelectTopic(q.topic_id);
                          onClose();
                        }}
                        className="p-3.5 hover:bg-[#FAF6EE]/60 transition cursor-pointer space-y-1"
                      >
                        <div className="flex items-center gap-2">
                          <span
                            className="text-[9px] font-bold px-1.5 py-0.2 rounded text-white"
                            style={{ backgroundColor: q.course_color || '#8B5A2B' }}
                          >
                            {q.course_code}
                          </span>
                          <span className="text-[10px] text-ink-pencil">
                            {q.topic_title}
                          </span>
                        </div>
                        <p className="text-xs font-medium text-ink-black font-serif">
                          {q.question_text}
                        </p>
                        <div className="text-[10px] text-emerald-700 font-bold">
                          ✓ Correct: {q.correct_answer}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Category 3: Visual Atlas Diagrams */}
              {results.diagrams && results.diagrams.length > 0 && (
                <div className="space-y-2">
                  <div className="text-[11px] font-bold text-ink-pencil uppercase tracking-wider flex items-center gap-1.5">
                    <Image className="w-3.5 h-3.5 text-blue-600" />
                    <span>Visual Atlas Diagrams ({results.diagrams.length})</span>
                  </div>

                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                    {results.diagrams.map(diag => (
                      <div
                        key={diag.diagram_id}
                        onClick={() => {
                          if (onOpenDiagrams) onOpenDiagrams();
                          onClose();
                        }}
                        className="p-2.5 rounded-xl border border-[#E2D9C8] hover:bg-[#FAF6EE] transition cursor-pointer flex items-center gap-3 bg-white"
                      >
                        <img
                          src={diag.file_path}
                          alt={diag.title}
                          className="w-12 h-12 object-contain rounded-md bg-[#FAF6EE] shrink-0 border border-[#E2D9C8]"
                        />
                        <div className="overflow-hidden">
                          <div className="text-xs font-bold text-ink-black truncate">{diag.title}</div>
                          <div className="text-[10px] text-ink-pencil truncate">{diag.caption}</div>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
