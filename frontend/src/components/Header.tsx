import React from 'react';
import { Search, Sun, Moon } from 'lucide-react';
import { AuthUser } from '../types';

interface HeaderProps {
  unresolvedMistakes: number;
  studiedTopicsCount: number;
  totalTopicsCount: number;
  onNavigate: (tab: string) => void;
  onOpenSearch?: () => void;
  onOpenCgpa?: () => void;
  theme?: 'parchment' | 'night';
  onToggleTheme?: () => void;
  user?: AuthUser | null;
  onOpenAuth?: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  studiedTopicsCount,
  totalTopicsCount,
  onNavigate,
  onOpenSearch,
  onOpenCgpa,
  theme = 'parchment',
  onToggleTheme,
  user,
  onOpenAuth
}) => {
  const progressPercent = totalTopicsCount > 0 ? Math.round((studiedTopicsCount / totalTopicsCount) * 100) : 0;

  return (
    <header className="border-b border-[#E2D9C8] bg-[#FBF8F2] px-4 py-3 sm:px-8">
      <div className="max-w-6xl mx-auto flex items-center justify-between gap-3">
        {/* Academic Notebook Branding */}
        <div
          onClick={() => onNavigate('notebook')}
          className="cursor-pointer group flex items-baseline gap-2.5 select-none shrink-0"
        >
          <span className="font-handwriting text-3xl sm:text-4xl font-bold text-ink-black tracking-tight group-hover:text-[#8B5A2B] transition">
            MAKI study
          </span>
          <span className="text-xs text-ink-pencil font-serif italic hidden md:inline">
            Medical Radiography Notebook
          </span>
        </div>

        {/* Right Actions: Theme Icon, Search, Progress/CGPA, Google Sign-In */}
        <div className="flex items-center gap-2 sm:gap-2.5">
          {/* Icon-only Parchment / Night Mode Toggle */}
          {onToggleTheme && (
            <button
              onClick={onToggleTheme}
              className="bg-white hover:bg-[#FAF6EE] p-2 rounded-lg border border-[#CBD5E1] text-ink-black transition cursor-pointer select-none flex items-center justify-center"
              title={theme === 'night' ? 'Switch to Parchment Day Mode' : 'Switch to Night Mode'}
              aria-label={theme === 'night' ? 'Switch to Parchment Day Mode' : 'Switch to Night Mode'}
            >
              {theme === 'night' ? (
                <Sun className="w-4 h-4 text-amber-400" />
              ) : (
                <Moon className="w-4 h-4 text-[#8B5A2B]" />
              )}
            </button>
          )}

          {/* Minimal Search Button */}
          {onOpenSearch && (
            <button
              onClick={onOpenSearch}
              className="bg-white hover:bg-[#FAF6EE] px-2.5 sm:px-3 py-1.5 rounded-lg border border-[#CBD5E1] flex items-center gap-2 text-xs text-ink-pencil hover:text-ink-black transition cursor-pointer"
              title="Search notes, questions, & diagrams (Ctrl+K)"
            >
              <Search className="w-3.5 h-3.5 text-[#8B5A2B]" />
              <span className="font-sans hidden sm:inline">Search</span>
              <kbd className="text-[10px] px-1.5 py-0.2 bg-[#FAF6EE] text-ink-pencil rounded border border-[#E2D9C8] hidden lg:inline">
                Ctrl K
              </kbd>
            </button>
          )}

          {/* Minimal Study Progress with Clickable CGPA & Target Forecaster */}
          <button
            onClick={onOpenCgpa}
            className="bg-white hover:bg-[#FAF6EE] px-2.5 sm:px-3.5 py-1.5 rounded-lg border border-[#CBD5E1] flex items-center gap-1.5 text-xs font-sans transition cursor-pointer text-ink-black font-semibold"
            title="Click to view Target CGPA Forecast & export Anki deck"
          >
            <span>{studiedTopicsCount}/{totalTopicsCount} Topics</span>
            <span className="text-ink-pencil font-normal hidden sm:inline">({progressPercent}%)</span>
          </button>

          {/* Sign in with Google to Save Progress */}
          {onOpenAuth && (
            <button
              onClick={onOpenAuth}
              className="bg-white hover:bg-[#FAF6EE] px-2.5 sm:px-3 py-1.5 rounded-lg border border-[#CBD5E1] flex items-center gap-1.5 text-xs font-sans transition cursor-pointer text-ink-black font-semibold"
              title={user ? `Signed in as ${user.email}` : 'Sign in with Google to save progress'}
            >
              {user ? (
                <>
                  {user.picture ? (
                    <img src={user.picture} alt={user.name} className="w-4 h-4 rounded-full" />
                  ) : (
                    <span className="w-4 h-4 rounded-full bg-[#8B5A2B] text-white text-[10px] flex items-center justify-center font-bold">
                      {(user.name || user.email)[0].toUpperCase()}
                    </span>
                  )}
                  <span className="hidden sm:inline max-w-[90px] truncate">{user.name || 'Saved'}</span>
                </>
              ) : (
                <>
                  <svg className="w-3.5 h-3.5 shrink-0" viewBox="0 0 24 24">
                    <path fill="#4285F4" d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17z"/>
                    <path fill="#34A853" d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.11-6.72-4.96H1.29v3.14C3.26 21.3 7.31 24 12 24z"/>
                    <path fill="#FBBC05" d="M5.28 14.24c-.24-.72-.38-1.49-.38-2.24s.14-1.52.38-2.24V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.99-3.14z"/>
                    <path fill="#EA4335" d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.99 3.14c.95-2.85 3.6-4.96 6.72-4.96z"/>
                  </svg>
                  <span className="hidden sm:inline">Sign in</span>
                </>
              )}
            </button>
          )}
        </div>
      </div>
    </header>
  );
};
