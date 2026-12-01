import React, { useState, useEffect } from 'react';
import { Course, Topic, Lesson, Question, QuizResult, Mistake, StudyPlanItem, DashboardData } from './types';
import * as api from './api';
import { Header } from './components/Header';
import { Navigation } from './components/Navigation';
import { CourseList } from './components/CourseList';
import { NotebookView } from './components/NotebookView';
import { QuizView } from './components/QuizView';
import { MistakesView } from './components/MistakesView';
import { PlannerView } from './components/PlannerView';
import { ExaminerModal } from './components/ExaminerModal';
import { ExamSimulatorView } from './components/ExamSimulatorView';
import { DiagramsView } from './components/DiagramsView';
import { SearchModal } from './components/SearchModal';
import { FlashcardsView } from './components/FlashcardsView';
import { PracticeHub } from './components/PracticeHub';
import { CgpaModal } from './components/CgpaModal';

export const App: React.FC = () => {
  const [currentTab, setCurrentTab] = useState<string>('notebook');
  const [dashboard, setDashboard] = useState<DashboardData | null>(null);
  const [courses, setCourses] = useState<Course[]>([]);
  const [selectedCourse, setSelectedCourse] = useState<Course | null>(null);
  const [courseDetail, setCourseDetail] = useState<(Course & { topics: Topic[]; documents: any[] }) | null>(null);
  const [selectedTopicId, setSelectedTopicId] = useState<string | null>(null);
  const [currentTopic, setCurrentTopic] = useState<Topic | null>(null);
  const [currentLesson, setCurrentLesson] = useState<Lesson | null>(null);
  const [lessonLoading, setLessonLoading] = useState<boolean>(false);
  const [quizQuestions, setQuizQuestions] = useState<Question[]>([]);
  const [mistakes, setMistakes] = useState<Mistake[]>([]);
  const [studyPlan, setStudyPlan] = useState<StudyPlanItem[]>([]);
  const [isExaminerOpen, setIsExaminerOpen] = useState<boolean>(false);
  const [isSearchOpen, setIsSearchOpen] = useState<boolean>(false);
  const [isCgpaOpen, setIsCgpaOpen] = useState<boolean>(false);
  const [notebookMode, setNotebookMode] = useState<'notebook' | 'clean' | 'revision' | 'pdf'>('notebook');
  const [theme, setTheme] = useState<'parchment' | 'night'>(() => {
    return (localStorage.getItem('maki_theme') as 'parchment' | 'night') || 'parchment';
  });

  const toggleTheme = () => {
    setTheme(prev => {
      const next = prev === 'night' ? 'parchment' : 'night';
      localStorage.setItem('maki_theme', next);
      return next;
    });
  };

  // Global Keyboard Shortcuts (Ctrl+K for search)
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        setIsSearchOpen(prev => !prev);
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  // Initial Load
  useEffect(() => {
    loadInitialData();
  }, []);

  const loadInitialData = async () => {
    try {
      const [dash, crs, mstk, pln] = await Promise.all([
        api.fetchDashboard(),
        api.fetchCourses(),
        api.fetchMistakes(),
        api.fetchStudyPlan()
      ]);
      setDashboard(dash);
      setCourses(crs);
      setMistakes(mstk);
      setStudyPlan(pln.plan || []);

      if (crs.length > 0 && !selectedCourse) {
        handleSelectCourse(crs[0]);
      }
    } catch (e) {
      console.error("Failed to load initial data", e);
    }
  };

  const handleSelectCourse = async (course: Course) => {
    setSelectedCourse(course);
    try {
      const detail = await api.fetchCourseDetail(course.id);
      setCourseDetail(detail);
      if (detail.topics.length > 0 && !selectedTopicId) {
        handleSelectTopic(detail.topics[0].id);
      }
    } catch (e) {
      console.error("Failed to load course details", e);
    }
  };

  const handleSelectTopic = async (topicId: string, openPdf: boolean = false) => {
    setNotebookMode(openPdf ? 'pdf' : 'notebook');
    setSelectedTopicId(topicId);
    setLessonLoading(true);
    setCurrentTab('notebook');
    try {
      const [tDetail, les] = await Promise.all([
        api.fetchTopicDetail(topicId),
        api.fetchTopicLesson(topicId)
      ]);
      setCurrentTopic(tDetail);
      setCurrentLesson(les);
    } catch (e) {
      console.error("Failed to load topic lesson", e);
    } finally {
      setLessonLoading(false);
    }
  };

  const handleTakeQuiz = async (topicId: string) => {
    try {
      const qData = await api.fetchTopicQuiz(topicId);
      setQuizQuestions(qData.questions || []);
      setCurrentTab('quiz');
    } catch (e) {
      console.error("Failed to load quiz", e);
    }
  };

  const handleSubmitQuiz = async (answers: { question_id: string; user_answer: string }[]) => {
    if (!selectedTopicId) throw new Error("No topic selected");
    const res = await api.submitQuizAnswers(selectedTopicId, answers, 60);
    // Refresh mistakes and dashboard
    const [mstk, dash] = await Promise.all([api.fetchMistakes(), api.fetchDashboard()]);
    setMistakes(mstk);
    setDashboard(dash);
    return res;
  };

  const handleResolveMistake = async (mistakeId: string) => {
    await api.resolveMistake(mistakeId);
    const mstk = await api.fetchMistakes();
    setMistakes(mstk);
  };

  const handleTogglePlan = async (planId: string) => {
    await api.togglePlanSession(planId);
    const pln = await api.fetchStudyPlan();
    setStudyPlan(pln.plan || []);
  };

  const handleRecalculatePlan = async (examDate: string) => {
    const res = await api.recalculateStudyPlan(examDate);
    setStudyPlan(res.plan || []);
  };

  const handleUpdateTopicStatus = async (topicId: string, status: string) => {
    await api.updateTopicStatus(topicId, status);
    if (selectedCourse) {
      handleSelectCourse(selectedCourse);
    }
    const dash = await api.fetchDashboard();
    setDashboard(dash);
  };

  return (
    <div className={`min-h-screen flex flex-col transition-colors duration-200 ${theme === 'night' ? 'night-mode bg-[#141210]' : 'bg-[#F0EDE6]'}`}>
      {/* Top Header */}
      <Header
        unresolvedMistakes={mistakes.filter(m => !m.is_resolved).length}
        studiedTopicsCount={dashboard?.studied_topics || 0}
        totalTopicsCount={dashboard?.total_topics || 31}
        onNavigate={setCurrentTab}
        onOpenSearch={() => setIsSearchOpen(true)}
        onOpenCgpa={() => setIsCgpaOpen(true)}
        theme={theme}
        onToggleTheme={toggleTheme}
      />

      {/* Navigation Tab Bar */}
      <Navigation
        currentTab={currentTab}
        onSelectTab={setCurrentTab}
        unresolvedMistakes={mistakes.filter(m => !m.is_resolved).length}
      />

      {/* Main Content Area */}
      <main className="flex-1 pb-16">
        {currentTab === 'notebook' && (
          selectedTopicId && currentLesson ? (
            <NotebookView
              lesson={currentLesson}
              topic={currentTopic}
              loading={lessonLoading}
              initialMode={notebookMode}
              onTakeQuiz={handleTakeQuiz}
              onUpdateStatus={handleUpdateTopicStatus}
              onOpenExaminer={() => setIsExaminerOpen(true)}
              onChangeTopic={() => setSelectedTopicId(null)}
            />
          ) : (
            <div className="max-w-5xl mx-auto py-6 px-4 space-y-4">
              <div className="bg-[#FAF6EE] p-5 rounded-2xl border border-[#E2D9C8] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <h2 className="font-handwriting text-3xl font-bold text-ink-black">Study Notebook &amp; Drive Library</h2>
                  <p className="text-xs text-ink-pencil font-sans">Choose any medical radiography discipline below to open handwritten notes or read original Google Drive PDFs directly.</p>
                </div>
                <a
                  href="https://drive.google.com/drive/folders/1dJwhwoUVx5u75VPvxUPsRxoAdp3Yaw59"
                  target="_blank"
                  rel="noopener noreferrer"
                  className="px-3.5 py-2 bg-white hover:bg-[#EFE6D5] border border-[#CBD5E1] rounded-lg text-xs font-bold text-ink-black shrink-0 transition"
                >
                  Open Google Drive Folder ↗
                </a>
              </div>
              <CourseList
                courses={courses}
                selectedCourse={selectedCourse}
                courseDetail={courseDetail}
                onSelectCourse={handleSelectCourse}
                onSelectTopic={handleSelectTopic}
              />
            </div>
          )
        )}

        {currentTab === 'practice' && (
          <PracticeHub
            courses={courses}
            currentTopic={currentTopic}
            selectedCourse={selectedCourse}
            quizQuestions={quizQuestions}
            onSubmitQuiz={handleSubmitQuiz}
            onOpenNotebookTopic={handleSelectTopic}
            onOpenMistakes={() => setCurrentTab('mistakes')}
            onOpenExaminer={() => setIsExaminerOpen(true)}
          />
        )}

        {currentTab === 'diagrams' && (
          <DiagramsView
            courses={courses}
            onOpenTopic={handleSelectTopic}
          />
        )}

        {currentTab === 'mistakes' && (
          <MistakesView
            mistakes={mistakes}
            onResolveMistake={handleResolveMistake}
            onOpenTopic={handleSelectTopic}
          />
        )}

        {currentTab === 'planner' && (
          <PlannerView
            plan={studyPlan}
            onToggleSession={handleTogglePlan}
            onOpenTopic={handleSelectTopic}
            onRecalculatePlan={handleRecalculatePlan}
          />
        )}
      </main>

      {/* Oral Examiner Viva Voce Modal */}
      <ExaminerModal
        isOpen={isExaminerOpen}
        onClose={() => setIsExaminerOpen(false)}
        topicId={currentTopic?.id || selectedTopicId || ''}
        topicTitle={currentTopic?.title || 'Medical Radiography Topic'}
        courseCode={selectedCourse?.code || 'COURSE'}
      />

      {/* Global Academic Concept Finder Modal */}
      <SearchModal
        isOpen={isSearchOpen}
        onClose={() => setIsSearchOpen(false)}
        onSelectTopic={handleSelectTopic}
        onOpenDiagrams={() => setCurrentTab('diagrams')}
      />

      {/* Target CGPA & Degree Forecaster Modal */}
      <CgpaModal
        isOpen={isCgpaOpen}
        onClose={() => setIsCgpaOpen(false)}
      />
    </div>
  );
};

export default App;
