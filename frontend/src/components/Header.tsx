import React from 'react';
import { Search } from 'lucide-react';

interface HeaderProps {
  unresolvedMistakes: number;
  studiedTopicsCount: number;
  totalTopicsCount: number;
  onNavigate: (tab: string) => void;
  onOpenSearch?: () => void;
  onOpenCgpa?: () => void;
  theme?: 'parchment' | 'night';
  onToggleTheme?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  studiedTopicsCount,
  totalTopicsCount,
  onNavigate,
  onOpenSearch,
  onOpenCgpa,
  theme = 'parchment',
  onToggleTheme
}) => {
  const progressPercent = totalTopicsCount > 0 ? Math.round((studiedTopicsCount / totalTopicsCount) * 100) : 0;

  return (
    <header className="border-b border-[#E2D9C8] bg-[#FBF8F2] px-4 py-3 sm:px-8">
      <div className="max-w-6xl mx-auto flex items-center justify-between gap-4">
        {/* Academic Notebook Branding - Clean, minimal, authentic */}
        <div 
          onClick={() => onNavigate('notebook')}
          className="cursor-pointer group flex items-baseline gap-2.5 select-none"
        >
          <span className="font-handwriting text-3xl sm:text-4xl font-bold text-ink-black tracking-tight group-hover:text-[#8B5A2B] transition">
            MAKI study
          </span>
          <span className="text-xs text-ink-pencil font-serif italic hidden sm:inline">
            Medical Radiography Notebook
          </span>
        </div>

        {/* Right Actions: Search, Night Mode & Study Progress */}
        <div className="flex items-center gap-2.5 sm:gap-3">
          {/* Parchment / Night Mode Toggle */}
          {onToggleTheme && (
            <button
              onClick={onToggleTheme}
              className="bg-white hover:bg-[#FAF6EE] px-2.5 py-1.5 rounded-lg border border-[#CBD5E1] flex items-center gap-1.5 text-xs text-ink-pencil hover:text-ink-black transition cursor-pointer select-none"
              title={theme === 'night' ? 'Switch to Parchment Day Mode' : 'Switch to Warm Charcoal Night Mode'}
            >
              <span className={`w-2 h-2 rounded-full ${theme === 'night' ? 'bg-amber-400' : 'bg-[#8B5A2B]'}`} />
              <span className="font-sans font-medium text-[11px] sm:text-xs">
                {theme === 'night' ? 'Night' : 'Parchment'}
              </span>
            </button>
          )}

          {/* Minimal Search Button */}
          {onOpenSearch && (
            <button
              onClick={onOpenSearch}
              className="bg-white hover:bg-[#FAF6EE] px-3 py-1.5 rounded-lg border border-[#CBD5E1] flex items-center gap-2 text-xs text-ink-pencil hover:text-ink-black transition cursor-pointer"
              title="Search notes, questions, & diagrams (Ctrl+K)"
            >
              <Search className="w-3.5 h-3.5 text-[#8B5A2B]" />
              <span className="font-sans">Search</span>
              <kbd className="text-[10px] px-1.5 py-0.2 bg-[#FAF6EE] text-ink-pencil rounded border border-[#E2D9C8] hidden sm:inline">
                Ctrl K
              </kbd>
            </button>
          )}

          {/* Minimal Study Progress with Clickable CGPA & Target Forecaster */}
          <button
            onClick={onOpenCgpa}
            className="bg-white hover:bg-[#FAF6EE] px-3.5 py-1.5 rounded-lg border border-[#CBD5E1] flex items-center gap-1.5 text-xs font-sans transition cursor-pointer text-ink-black font-semibold"
            title="Click to view Target CGPA Forecast & export Anki deck"
          >
            <span>{studiedTopicsCount}/{totalTopicsCount} Topics</span>
            <span className="text-ink-pencil font-normal">({progressPercent}%)</span>
          </button>
        </div>
      </div>
    </header>
  );
};