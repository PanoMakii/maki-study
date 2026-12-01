import React, { useState, useEffect } from 'react';
import { AuthUser, Course, Topic, Lesson, Question, Mistake, StudyPlanItem, DashboardData } from './types';
import * as api from './api';
import { Header } from './components/Header';
import { Navigation } from './components/Navigation';
import { CourseList } from './components/CourseList';
import { NotebookView } from './components/NotebookView';
import { PdfsView } from './components/PdfsView';
import { MistakesView } from './components/MistakesView';
import { PlannerView } from './components/PlannerView';
import { ExaminerModal } from './components/ExaminerModal';
import { SearchModal } from './components/SearchModal';
import { PracticeHub } from './components/PracticeHub';
import { CgpaModal } from './components/CgpaModal';
import { GoogleAuthModal } from './components/GoogleAuthModal';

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
  const [selectedPdfDocId, setSelectedPdfDocId] = useState<string | null>(null);

  const [isExaminerOpen, setIsExaminerOpen] = useState<boolean>(false);
  const [isSearchOpen, setIsSearchOpen] = useState<boolean>(false);
  const [isCgpaOpen, setIsCgpaOpen] = useState<boolean>(false);
  const [isAuthOpen, setIsAuthOpen] = useState<boolean>(false);

  const [theme, setTheme] = useState<'parchment' | 'night'>(() => {
    return (localStorage.getItem('maki_theme') as 'parchment' | 'night') || 'parchment';
  });

  // Google Sign-In & Cloud Progress Sync state
  const [authToken, setAuthToken] = useState<string | null>(() => localStorage.getItem('maki_auth_token'));
  const [authUser, setAuthUser] = useState<AuthUser | null>(() => {
    try {
      const raw = localStorage.getItem('maki_auth_user');
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });
  const [lastSyncedAt, setLastSyncedAt] = useState<string | null>(() => localStorage.getItem('maki_last_synced'));

  const toggleTheme = () => {
    setTheme(prev => {
      const next = prev === 'night' ? 'parchment' : 'night';
      localStorage.setItem('maki_theme', next);
      return next;
    });
  };

  const syncIfSignedIn = async () => {
    if (!authToken) return;
    try {
      const res = await api.syncProgressToCloud(authToken);
      if (res.synced_at) {
        setLastSyncedAt(res.synced_at);
        localStorage.setItem('maki_last_synced', res.synced_at);
      }
    } catch (e) {
      console.error('Background progress sync skipped:', e);
    }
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
      console.error('Failed to load initial data', e);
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
      console.error('Failed to load course details', e);
    }
  };

  const handleSelectTopic = async (topicId: string, openPdf: boolean = false) => {
    if (!topicId) return;

    if (openPdf) {
      try {
        const tDocs = await api.fetchTopicDocuments(topicId);
        if (tDocs && tDocs.length > 0) {
          setSelectedPdfDocId(tDocs[0].id);
        }
      } catch {
        // Fallback: open PDFs view directly
      }
      setCurrentTab('pdfs');
      return;
    }

    setSelectedTopicId(topicId);
    setLessonLoading(true);
    setCurrentTab('notebook');
    try {
      const [tDetail, les, qData] = await Promise.all([
        api.fetchTopicDetail(topicId),
        api.fetchTopicLesson(topicId),
        api.fetchTopicQuiz(topicId).catch(() => ({ questions: [] }))
      ]);
      setCurrentTopic(tDetail);
      setCurrentLesson(les);
      setQuizQuestions(qData.questions || []);
    } catch (e) {
      console.error('Failed to load topic lesson', e);
    } finally {
      setLessonLoading(false);
    }
  };

  const handleSubmitQuiz = async (answers: { question_id: string; user_answer: string }[]) => {
    if (!selectedTopicId) throw new Error('No topic selected');
    const res = await api.submitQuizAnswers(selectedTopicId, answers, 60);
    const [mstk, dash] = await Promise.all([api.fetchMistakes(), api.fetchDashboard()]);
    setMistakes(mstk);
    setDashboard(dash);
    syncIfSignedIn();
    return res;
  };

  const handleExamSubmitted = async () => {
    const [mstk, dash] = await Promise.all([api.fetchMistakes(), api.fetchDashboard()]);
    setMistakes(mstk);
    setDashboard(dash);
    syncIfSignedIn();
  };

  const handleResolveMistake = async (mistakeId: string) => {
    await api.resolveMistake(mistakeId);
    const [mstk, dash] = await Promise.all([api.fetchMistakes(), api.fetchDashboard()]);
    setMistakes(mstk);
    setDashboard(dash);
    syncIfSignedIn();
  };

  const handleUnresolveMistake = async (mistakeId: string) => {
    await api.unresolveMistake(mistakeId);
    const [mstk, dash] = await Promise.all([api.fetchMistakes(), api.fetchDashboard()]);
    setMistakes(mstk);
    setDashboard(dash);
    syncIfSignedIn();
  };

  const handleTogglePlan = async (planId: string) => {
    await api.togglePlanSession(planId);
    const pln = await api.fetchStudyPlan();
    setStudyPlan(pln.plan || []);
    syncIfSignedIn();
  };

  const handleRecalculatePlan = async (examDate: string) => {
    const res = await api.recalculateStudyPlan(examDate);
    setStudyPlan(res.plan || []);
    syncIfSignedIn();
  };

  const handleUpdateTopicStatus = async (topicId: string, status: string) => {
    await api.updateTopicStatus(topicId, status);
    if (selectedCourse) {
      handleSelectCourse(selectedCourse);
    }
    const dash = await api.fetchDashboard();
    setDashboard(dash);
    syncIfSignedIn();
  };

  const handleAuthSuccess = async (token: string, user: AuthUser, progress: any) => {
    setAuthToken(token);
    setAuthUser(user);
    localStorage.setItem('maki_auth_token', token);
    localStorage.setItem('maki_auth_user', JSON.stringify(user));
    if (progress?.synced_at) {
      setLastSyncedAt(progress.synced_at);
      localStorage.setItem('maki_last_synced', progress.synced_at);
    }
    await loadInitialData();
  };

  const handleSignOut = () => {
    setAuthToken(null);
    setAuthUser(null);
    setLastSyncedAt(null);
    localStorage.removeItem('maki_auth_token');
    localStorage.removeItem('maki_auth_user');
    localStorage.removeItem('maki_last_synced');
  };

  return (
    <div className={`min-h-screen flex flex-col transition-colors duration-200 ${theme === 'night' ? 'night-mode bg-[#141210]' : 'bg-[#F0EDE6]'}`}>
      {/* Top Header */}
      <Header
        unresolvedMistakes={mistakes.filter(m => !m.is_resolved).length}
        studiedTopicsCount={dashboard?.studied_topics || 0}
        totalTopicsCount={dashboard?.total_topics || 43}
        onNavigate={setCurrentTab}
        onOpenSearch={() => setIsSearchOpen(true)}
        onOpenCgpa={() => setIsCgpaOpen(true)}
        theme={theme}
        onToggleTheme={toggleTheme}
        user={authUser}
        onOpenAuth={() => setIsAuthOpen(true)}
      />

      {/* Exact 5-Tab Navigation Bar: Notebook, PDFs, Practice & CBT, My Mistakes, Study Planner */}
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
              onUpdateStatus={handleUpdateTopicStatus}
              onOpenExaminer={() => setIsExaminerOpen(true)}
              onChangeTopic={() => setSelectedTopicId(null)}
            />
          ) : (
            <div className="max-w-5xl mx-auto py-6 px-4 space-y-4">
              <div className="bg-[#FAF6EE] p-5 rounded-2xl border border-[#E2D9C8] flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <h2 className="font-handwriting text-3xl font-bold text-ink-black">Study Notebook</h2>
                  <p className="text-xs text-ink-pencil font-sans">Choose any course and topic below to open its study notes or launch AI Oral Viva.</p>
                </div>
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

        {currentTab === 'pdfs' && (
          <PdfsView
            courses={courses}
            initialDocId={selectedPdfDocId}
          />
        )}

        {currentTab === 'practice' && (
          <PracticeHub
            courses={courses}
            currentTopic={currentTopic}
            selectedCourse={selectedCourse}
            quizQuestions={quizQuestions}
            onSubmitQuiz={handleSubmitQuiz}
            onOpenNotebookTopic={(tid) => handleSelectTopic(tid, false)}
            onOpenMistakes={() => setCurrentTab('mistakes')}
            onExamSubmitted={handleExamSubmitted}
          />
        )}

        {currentTab === 'mistakes' && (
          <MistakesView
            mistakes={mistakes}
            onResolveMistake={handleResolveMistake}
            onUnresolveMistake={handleUnresolveMistake}
            onOpenTopic={(tid) => handleSelectTopic(tid, false)}
          />
        )}

        {currentTab === 'planner' && (
          <PlannerView
            plan={studyPlan}
            onToggleSession={handleTogglePlan}
            onOpenTopic={(tid) => handleSelectTopic(tid, false)}
            onRecalculatePlan={handleRecalculatePlan}
          />
        )}
      </main>

      {/* Oral Examiner Viva Voce AI Modal */}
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
        onSelectTopic={(tid) => handleSelectTopic(tid, false)}
      />

      {/* Target CGPA Forecaster Modal */}
      <CgpaModal
        isOpen={isCgpaOpen}
        onClose={() => setIsCgpaOpen(false)}
      />

      {/* Google Sign-In & Cloud Progress Sync Modal */}
      <GoogleAuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        user={authUser}
        lastSyncedAt={lastSyncedAt}
        onAuthSuccess={handleAuthSuccess}
        onSignOut={handleSignOut}
        onManualSync={syncIfSignedIn}
      />
    </div>
  );
};

export default App;
