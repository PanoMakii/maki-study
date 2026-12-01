export interface Course {
  id: string;
  code: string;
  title: string;
  description: string;
  credit_units: number;
  icon: string;
  color: string;
  total_topics: number;
  studied_topics: number;
  mastered_topics: number;
  revision_topics: number;
  total_documents: number;
}

export interface Topic {
  id: string;
  course_id: string;
  title: string;
  sequence_order: number;
  estimated_study_minutes: number;
  status: 'not_started' | 'currently_studying' | 'studied' | 'needs_revision' | 'mastered';
  mastery_score: number;
  last_studied_at: string | null;
  has_lesson?: boolean;
  question_count?: number;
}

export interface DocumentSection {
  id: string;
  section_title: string | null;
  page_number: number | null;
  slide_number: number | null;
  content: string;
  content_type: 'text' | 'heading' | 'table' | 'list' | 'definition' | 'equation' | 'caption';
  heading_level: number;
  image_references_json?: string;
}

export interface ComparisonTable {
  title: string;
  headers: string[];
  rows: string[][];
}

export interface Lesson {
  id: string;
  topic_id: string;
  course_id: string;
  course_code?: string;
  course_title?: string;
  topic_title?: string;
  title: string;
  introduction: string;
  learning_objectives: string[];
  foundation_concepts: string;
  detailed_notes_markdown: string;
  comparisons_tables: ComparisonTable[];
  exam_focus_points: string[];
  quick_revision_summary: string;
  source_references: string[];
  ai_model_used?: string;
  is_cached?: boolean;
  offline_mode?: boolean;
}

export interface Question {
  id: string;
  topic_id: string;
  course_id: string;
  question_text: string;
  question_type: 'mcq' | 'written' | 'fill_in_the_gap' | 'true_false' | 'scenario' | 'diagram_based';
  difficulty: 'easy' | 'intermediate' | 'difficult' | 'exam_standard';
  options: string[];
  correct_answer: string;
  explanation: string;
  source_reference: string;
}

export interface QuizResult {
  attempt_id: string;
  score: number;
  total_questions: number;
  percentage: number;
  status: string;
  results: {
    question_id: string;
    user_answer: string;
    is_correct: boolean;
    marks_awarded: number;
    correct_answer: string;
    explanation: string;
    feedback: string;
  }[];
}

export interface Mistake {
  id: string;
  question_id: string;
  topic_id: string;
  course_id: string;
  course_code: string;
  topic_title: string;
  question_text: string;
  question_type: string;
  options_json?: string;
  user_last_answer: string;
  correct_answer: string;
  explanation: string;
  mistake_count: number;
  is_resolved: boolean;
  last_attempted_at: string;
}

export interface StudyPlanItem {
  id: string;
  course_id: string;
  topic_id: string;
  topic_title: string;
  course_code: string;
  course_color: string;
  scheduled_date: string;
  session_type: 'new_topic' | 'revision' | 'quiz' | 'mock_exam' | 'mistakes_review';
  status: 'pending' | 'completed' | 'skipped' | 'rescheduled';
  duration_minutes: number;
}

export interface DashboardData {
  total_courses: number;
  total_topics: number;
  studied_topics: number;
  mastered_topics: number;
  revision_topics: number;
  total_questions: number;
  unresolved_mistakes: number;
  recent_topics: {
    id: string;
    title: string;
    status: string;
    mastery_score: number;
    course_code: string;
    course_color: string;
  }[];
}

export interface ExamSession {
  course_id: string;
  course_code: string;
  course_title: string;
  duration_minutes: number;
  total_questions: number;
  questions: Question[];
}

export interface ExamResultItem {
  question_id: string;
  topic_title: string;
  question_text?: string;
  question_type?: string;
  options?: string[];
  user_answer: string;
  correct_answer: string;
  is_correct: boolean;
  explanation: string;
  marking_rubric?: string[];
}

export interface ExamResult {
  exam_id: string;
  score: number;
  total_questions: number;
  percentage: number;
  passed: boolean;
  weak_topics: string[];
  results: ExamResultItem[];
}

export interface ExamHistoryItem {
  id: string;
  course_id: string;
  course_code: string;
  course_title: string;
  title: string;
  duration_minutes: number;
  total_questions: number;
  score: number;
  percentage: number;
  passed: boolean;
  weak_topics: string[];
  completed_at: string;
}

export interface DiagramItem {
  id: string;
  topic_id: string;
  course_id: string;
  course_code: string;
  course_title: string;
  course_color: string;
  topic_title: string;
  title: string;
  caption: string;
  file_path: string;
  diagram_type: string;
  source_reference: string;
}

export interface SearchResult {
  query: string;
  total_matches: number;
  sections: {
    section_id: string;
    title: string;
    snippet: string;
    topic_id: string;
    topic_title: string;
    course_code: string;
    course_color: string;
    location: string;
  }[];
  questions: {
    question_id: string;
    question_text: string;
    question_type: string;
    correct_answer: string;
    explanation: string;
    topic_id: string;
    topic_title: string;
    course_code: string;
    course_color: string;
  }[];
  diagrams: {
    diagram_id: string;
    title: string;
    caption: string;
    file_path: string;
    diagram_type: string;
    topic_id: string;
    topic_title: string;
    course_code: string;
    course_color: string;
  }[];
}

export interface Flashcard {
  id: string;
  course_id: string;
  topic_id: string;
  course_code: string;
  course_color: string;
  topic_title: string;
  front_term: string;
  back_definition: string;
  mnemonic_hint?: string;
  source_reference?: string;
  box: number;
  interval_days: number;
  repetitions: number;
  next_review_at?: string;
}

export interface FlashcardStats {
  total_cards: number;
  due_today: number;
  box_counts: Record<string, number>;
}

export interface SpotterStation {
  station_number: number;
  diagram_id: string;
  course_id: string;
  course_code: string;
  course_title: string;
  course_color: string;
  image_url: string;
  diagram_type: string;
  prompt: string;
  options: string[];
  correct_answer: string;
  clinical_significance: string;
  source_reference: string;
}

export interface SpotterSession {
  title: string;
  station_duration_seconds: number;
  total_stations: number;
  stations: SpotterStation[];
}

export interface SpotterResultItem {
  diagram_id: string;
  title: string;
  course_code: string;
  image_url: string;
  user_answer: string;
  correct_answer: string;
  is_correct: boolean;
  clinical_significance: string;
}

export interface SpotterSubmitResult {
  total_stations: number;
  score: number;
  percentage: number;
  passed: boolean;
  grade_classification: string;
  results: SpotterResultItem[];
}

export interface CgpaCourse {
  course_id: string;
  code: string;
  title: string;
  color: string;
  credit_units: number;
  projected_score: number;
  grade_letter: string;
  grade_point: number;
  status: string;
  total_topics: number;
  completed_topics: number;
}

export interface CgpaForecast {
  cgpa: number;
  max_gpa: number;
  total_credits: number;
  degree_class: string;
  class_color: string;
  risk_courses: string[];
  courses: CgpaCourse[];
}

export interface VaultDocument {
  id: string;
  file_name: string;
  file_extension: string;
  file_size: number;
  relative_path?: string;
  course_id?: string;
  course_code?: string;
  course_title?: string;
  topic_id?: string;
  topic_title?: string;
  google_drive_id?: string;
  drive_view_url?: string | null;
  drive_preview_url?: string | null;
  drive_download_url?: string | null;
  drive_folder_url?: string;
  is_pdf: boolean;
  is_drive_viewable?: boolean;
  stream_url?: string | null;
}

export interface DocumentTextResponse {
  document_id: string;
  file_name: string;
  file_extension: string;
  chunks: { label: string; text: string }[];
  total_chunks: number;
}

export interface CramSheet {
  topic_id: string;
  course_id: string;
  course_code: string;
  course_title: string;
  title: string;
  quick_revision_summary: string;
  exam_focus_points: string[];
  is_cached: boolean;
}

export interface AuthUser {
  id: string;
  email: string;
  name: string;
  picture?: string;
  auth_provider?: string;
}
