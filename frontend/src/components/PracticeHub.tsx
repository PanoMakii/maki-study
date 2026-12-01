import React, { useState } from 'react';
import { Course, Topic, Question } from '../types';
import { ExamSimulatorView } from './ExamSimulatorView';
import { FlashcardsView } from './FlashcardsView';
import { QuizView } from './QuizView';
import { SpotterStationsView } from './SpotterStationsView';
import { CramSheetView } from './CramSheetView';

interface PracticeHubProps {
  courses: Course[];
  currentTopic: Topic | null;
  selectedCourse: Course | null;
  quizQuestions: Question[];
  onSubmitQuiz: (answers: { question_id: string; user_answer: string }[]) => Promise<any>;
  onOpenNotebookTopic: (topicId: string) => void;
  onOpenMistakes: () => void;
  onExamSubmitted?: () => void;
  defaultSubTab?: 'exam' | 'cram' | 'spotters' | 'flashcards' | 'quiz';
}

export const PracticeHub: React.FC<PracticeHubProps> = ({
  courses,
  currentTopic,
  selectedCourse,
  quizQuestions,
  onSubmitQuiz,
  onOpenNotebookTopic,
  onOpenMistakes,
  onExamSubmitted,
  defaultSubTab = 'exam'
}) => {
  const [subTab, setSubTab] = useState<'exam' | 'cram' | 'spotters' | 'flashcards' | 'quiz'>(defaultSubTab);

  const subTabs = [
    { id: 'exam' as const, label: 'Exam Hall (Paper I & II)' },
    { id: 'cram' as const, label: 'Cram Sheet' },
    { id: 'spotters' as const, label: 'Bell-Ringer Spotters' },
    { id: 'flashcards' as const, label: 'Flashcards' },
    { id: 'quiz' as const, label: 'Topic Quiz' },
  ];

  return (
    <div className="space-y-6">
      {/* Minimal Sub-Tab Selector */}
      <div className="max-w-6xl mx-auto px-4 pt-4">
        <div className="inline-flex flex-wrap bg-[#EFE6D5] p-1 rounded-xl border border-[#E2D9C8]">
          {subTabs.map(tab => {
            const isActive = subTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setSubTab(tab.id)}
                className={`px-4 py-2 rounded-lg text-xs font-sans tracking-wide transition cursor-pointer ${
                  isActive
                    ? 'bg-white text-ink-black shadow-xs font-bold'
                    : 'text-ink-pencil hover:text-ink-black'
                }`}
              >
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Sub-Tab View Rendering */}
      <div>
        {subTab === 'exam' && (
          <ExamSimulatorView
            courses={courses}
            onOpenNotebookTopic={onOpenNotebookTopic}
            onOpenMistakes={onOpenMistakes}
            onExamSubmitted={onExamSubmitted}
          />
        )}

        {subTab === 'cram' && (
          <CramSheetView
            courses={courses}
            onOpenTopic={onOpenNotebookTopic}
          />
        )}

        {subTab === 'spotters' && (
          <SpotterStationsView
            onOpenAtlas={() => onOpenNotebookTopic('')}
          />
        )}

        {subTab === 'flashcards' && (
          <FlashcardsView
            courses={courses}
            onOpenTopic={onOpenNotebookTopic}
          />
        )}

        {subTab === 'quiz' && (
          <QuizView
            topicTitle={currentTopic?.title || 'Current Topic'}
            courseCode={selectedCourse?.code || 'COURSE'}
            questions={quizQuestions}
            onSubmitQuiz={onSubmitQuiz}
            onBackToNotebook={() => onOpenNotebookTopic(currentTopic?.id || '')}
          />
        )}
      </div>
    </div>
  );
};
