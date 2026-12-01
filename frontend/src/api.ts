import { Course, Topic, Lesson, Question, QuizResult, Mistake, StudyPlanItem, DashboardData } from './types';

const API_BASE = '/api';

export async function fetchDashboard(): Promise<DashboardData> {
  const res = await fetch(`${API_BASE}/dashboard`);
  return res.json();
}

export async function fetchCourses(): Promise<Course[]> {
  const res = await fetch(`${API_BASE}/courses`);
  return res.json();
}

export async function fetchCourseDetail(courseId: string): Promise<Course & { topics: Topic[]; documents: any[] }> {
  const res = await fetch(`${API_BASE}/courses/${courseId}`);
  return res.json();
}

export async function fetchTopicDetail(topicId: string): Promise<Topic & { sections: any[]; has_lesson: boolean }> {
  const res = await fetch(`${API_BASE}/topics/${topicId}`);
  return res.json();
}

export async function updateTopicStatus(topicId: string, status: string): Promise<void> {
  await fetch(`${API_BASE}/topics/${topicId}/status`, {
    method: 'PATCH',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ status })
  });
}

export async function fetchTopicLesson(topicId: string): Promise<Lesson> {
  const res = await fetch(`${API_BASE}/lessons/topic/${topicId}`);
  return res.json();
}

export async function fetchTopicQuiz(topicId: string): Promise<{ topic_id: string; questions: Question[] }> {
  const res = await fetch(`${API_BASE}/quizzes/topic/${topicId}`);
  return res.json();
}

export async function submitQuizAnswers(topicId: string, answers: { question_id: string; user_answer: string }[], durationSeconds: number): Promise<QuizResult> {
  const res = await fetch(`${API_BASE}/quizzes/submit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ topic_id: topicId, answers, duration_seconds: durationSeconds })
  });
  return res.json();
}

export async function fetchMistakes(): Promise<Mistake[]> {
  const res = await fetch(`${API_BASE}/mistakes`);
  return res.json();
}

export async function resolveMistake(mistakeId: string): Promise<void> {
  await fetch(`${API_BASE}/mistakes/${mistakeId}/resolve`, { method: 'POST' });
}

export async function unresolveMistake(mistakeId: string): Promise<void> {
  await fetch(`${API_BASE}/mistakes/${mistakeId}/unresolve`, { method: 'POST' });
}

export async function fetchStudyPlan(): Promise<{ plan: StudyPlanItem[] }> {
  const res = await fetch(`${API_BASE}/planner`);
  return res.json();
}

export async function togglePlanSession(planId: string): Promise<void> {
  await fetch(`${API_BASE}/planner/${planId}/toggle`, { method: 'PATCH' });
}

export async function recalculateStudyPlan(examDate: string): Promise<{ plan: StudyPlanItem[]; days_available: number }> {
  const res = await fetch(`${API_BASE}/planner/recalculate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ exam_date: examDate })
  });
  return res.json();
}

export async function generateMockExam(
  courseId: string,
  questionCount: number = 20,
  durationMinutes: number = 30,
  examMode: string = 'cbt'
): Promise<import('./types').ExamSession> {
  const res = await fetch(`${API_BASE}/exams/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      course_id: courseId,
      question_count: questionCount,
      duration_minutes: durationMinutes,
      exam_mode: examMode
    })
  });
  return res.json();
}

export async function submitMockExam(
  courseId: string,
  examTitle: string,
  durationMinutes: number,
  answers: { question_id: string; user_answer: string }[],
  flaggedIds: string[] = []
): Promise<import('./types').ExamResult> {
  const res = await fetch(`${API_BASE}/exams/submit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      course_id: courseId,
      exam_title: examTitle,
      duration_minutes: durationMinutes,
      answers,
      flagged_ids: flaggedIds
    })
  });
  return res.json();
}

export async function fetchExamHistory(): Promise<import('./types').ExamHistoryItem[]> {
  const res = await fetch(`${API_BASE}/exams/history`);
  return res.json();
}

export async function fetchDiagrams(courseId?: string, topicId?: string): Promise<import('./types').DiagramItem[]> {
  const params = new URLSearchParams();
  if (courseId && courseId !== 'all') params.append('course_id', courseId);
  if (topicId) params.append('topic_id', topicId);
  const res = await fetch(`${API_BASE}/diagrams?${params.toString()}`);
  return res.json();
}

export async function searchAcademic(query: string): Promise<import('./types').SearchResult> {
  const res = await fetch(`${API_BASE}/search?q=${encodeURIComponent(query)}`);
  return res.json();
}

export async function fetchFlashcards(courseId?: string, box?: number, dueOnly: boolean = false): Promise<import('./types').Flashcard[]> {
  const params = new URLSearchParams();
  if (courseId && courseId !== 'all') params.append('course_id', courseId);
  if (box !== undefined) params.append('box', box.toString());
  if (dueOnly) params.append('due_only', 'true');
  const res = await fetch(`${API_BASE}/flashcards?${params.toString()}`);
  return res.json();
}

export async function reviewFlashcard(cardId: string, rating: string): Promise<any> {
  const res = await fetch(`${API_BASE}/flashcards/${cardId}/review`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ rating })
  });
  return res.json();
}

export async function fetchFlashcardStats(): Promise<import('./types').FlashcardStats> {
  const res = await fetch(`${API_BASE}/flashcards/stats`);
  return res.json();
}

export async function fetchSpotters(limit: number = 10): Promise<import('./types').SpotterSession> {
  const res = await fetch(`${API_BASE}/spotters?limit=${limit}`);
  return res.json();
}

export async function submitSpotters(stationAnswers: { diagram_id: string; user_answer: string }[]): Promise<import('./types').SpotterSubmitResult> {
  const res = await fetch(`${API_BASE}/spotters/submit`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ station_answers: stationAnswers })
  });
  return res.json();
}

export async function fetchCgpaForecast(): Promise<import('./types').CgpaForecast> {
  const res = await fetch(`${API_BASE}/analytics/cgpa`);
  return res.json();
}

export function getAnkiExportUrl(): string {
  return `${API_BASE}/analytics/export-anki`;
}

export async function fetchTopicDocuments(topicId: string): Promise<import('./types').VaultDocument[]> {
  const res = await fetch(`${API_BASE}/documents/topic/${topicId}`);
  return res.json();
}

export async function fetchAllDocuments(courseId?: string): Promise<import('./types').VaultDocument[]> {
  const params = new URLSearchParams();
  if (courseId && courseId !== 'all') params.append('course_id', courseId);
  const res = await fetch(`${API_BASE}/documents?${params.toString()}`);
  return res.json();
}

export async function fetchDocumentText(docId: string): Promise<import('./types').DocumentTextResponse> {
  const res = await fetch(`${API_BASE}/documents/${docId}/text`);
  return res.json();
}

export async function fetchCramSheets(): Promise<import('./types').CramSheet[]> {
  const res = await fetch(`${API_BASE}/lessons/cram-sheets`);
  return res.json();
}

export async function fetchAuthConfig(): Promise<{ google_client_id: string; google_oauth_enabled: boolean }> {
  const res = await fetch(`${API_BASE}/auth/config`);
  return res.json();
}

export async function signInWithGoogle(payload: {
  credential?: string;
  email?: string;
  name?: string;
  picture?: string;
}): Promise<{ token: string; user: import('./types').AuthUser; progress: any }> {
  const res = await fetch(`${API_BASE}/auth/google`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: 'Sign-in failed' }));
    throw new Error(err.detail || 'Sign-in failed');
  }
  return res.json();
}

export async function syncProgressToCloud(token: string, progress?: any): Promise<{ success: boolean; synced_at?: string }> {
  const res = await fetch(`${API_BASE}/auth/progress`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`
    },
    body: JSON.stringify({ progress: progress || null })
  });
  return res.json();
}
