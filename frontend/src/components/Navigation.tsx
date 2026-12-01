import React from 'react';

interface NavigationProps {
  currentTab: string;
  onSelectTab: (tab: string) => void;
  unresolvedMistakes: number;
}

export const Navigation: React.FC<NavigationProps> = ({
  currentTab,
  onSelectTab,
  unresolvedMistakes
}) => {
  const tabs = [
    { id: 'notebook', label: 'Notebook' },
    { id: 'pdfs', label: 'PDFs' },
    { id: 'practice', label: 'Practice & CBT' },
    { id: 'mistakes', label: 'My Mistakes', badge: unresolvedMistakes },
    { id: 'planner', label: 'Study Planner' },
  ];

  return (
    <nav className="bg-[#FAF6EE] border-b border-[#E2D9C8] px-4 sm:px-8 overflow-x-auto">
      <div className="max-w-6xl mx-auto flex items-center gap-1 sm:gap-2">
        {tabs.map((tab) => {
          const isActive = currentTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => onSelectTab(tab.id)}
              className={`flex items-center gap-1.5 px-3.5 sm:px-5 py-2.5 sm:py-3 text-xs sm:text-sm font-sans tracking-wide transition border-b-2 cursor-pointer whitespace-nowrap ${
                isActive
                  ? 'border-[#8B5A2B] text-ink-black font-bold bg-[#EFE6D5]/60'
                  : 'border-transparent text-ink-pencil hover:text-ink-black hover:bg-[#F4EEE0]/40'
              }`}
            >
              <span>{tab.label}</span>
              {tab.badge !== undefined && tab.badge > 0 && (
                <span className="ml-1 text-[10px] px-1.5 py-0.2 rounded-full bg-ink-red text-white font-bold">
                  {tab.badge}
                </span>
              )}
            </button>
          );
        })}
      </div>
    </nav>
  );
};
