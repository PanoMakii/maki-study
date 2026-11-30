import React, { useState } from 'react';
import { Course, Topic, Question } from '../types';
import { ExamSimulatorView } from './ExamSimulatorView';
import { FlashcardsView } from './FlashcardsView';
import { QuizView } from './QuizView';
import { SpotterStationsView } from './SpotterStationsView';
import { GraduationCap, Layers, CheckSquare, BrainCircuit, Timer } from 'lucide-react';

interface PracticeHubProps {
  courses: Course[];
  currentTopic: Topic | null;
  selectedCourse: Course | null;
  quizQuestions: Question[];
  onSubmitQuiz: (answers: { question_id: string; user_answer: string }[]) => Promise<any>;
  onOpenNotebookTopic: (topicId: string) => void;
  onOpenMistakes: () => void;
  onOpenExaminer: () => void;
  defaultSubTab?: 'exam' | 'flashcards' | 'quiz' | 'spotters' | 'examiner';
}

export const PracticeHub: React.FC<PracticeHubProps> = ({
  courses,
  currentTopic,
  selectedCourse,
  quizQuestions,
  onSubmitQuiz,
  onOpenNotebookTopic,
  onOpenMistakes,
  onOpenExaminer,
  defaultSubTab = 'exam'
}) => {
  const [subTab, setSubTab] = useState<'exam' | 'flashcards' | 'quiz' | 'spotters' | 'examiner'>(defaultSubTab);

  const subTabs = [
    { id: 'exam' as const, label: 'Exam Hall (Paper I & II)' },
    { id: 'spotters' as const, label: 'Bell-Ringer Spotters' },
    { id: 'flashcards' as const, label: 'Flashcards' },
    { id: 'quiz' as const, label: 'Topic Quiz' },
    { id: 'examiner' as const, label: 'Oral Viva' },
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

        {subTab === 'examiner' && (
          <div className="max-w-4xl mx-auto py-8 px-4 space-y-6">
            <div className="bg-[#FAF6EE] p-6 rounded-2xl border border-[#E2D9C8] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="space-y-1">
                <h2 className="font-handwriting text-3xl font-bold text-ink-black">
                  Oral Viva Voce Simulation
                </h2>
                <p className="text-xs text-ink-pencil font-sans">
                  Interactive viva with an AI university professor evaluating your depth of understanding.
                </p>
              </div>
              <button
                onClick={onOpenExaminer}
                className="px-6 py-2.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-xl shadow-xs transition shrink-0 cursor-pointer"
              >
                Start Viva on Current Topic
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
