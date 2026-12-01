import React from 'react';
import { Course, Topic } from '../types';
import { BookOpen, FileText, CheckCircle2, Clock, ChevronRight, AlertCircle, Award } from 'lucide-react';

interface CourseListProps {
  courses: Course[];
  selectedCourse: Course | null;
  courseDetail: (Course & { topics: Topic[]; documents: any[] }) | null;
  onSelectCourse: (course: Course) => void;
  onSelectTopic: (topicId: string, openPdf?: boolean) => void;
}

export const CourseList: React.FC<CourseListProps> = ({
  courses,
  selectedCourse,
  courseDetail,
  onSelectCourse,
  onSelectTopic
}) => {
  return (
    <div className="max-w-7xl mx-auto py-6 px-4 space-y-8">
      {/* Overview Banner */}
      <div className="bg-[#FAF6EE] p-6 rounded-xl border border-[#E2D9C8] shadow-xs">
        <h2 className="font-handwriting text-3xl font-bold text-ink-black mb-1">
          Academic Courses & Curriculum Library
        </h2>
        <p className="text-xs text-ink-pencil font-sans">
          Organized from your university lecture notes, PPT slides, textbooks, and practice materials.
        </p>
      </div>

      {/* Course Cards Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
        {courses.map((course) => {
          const isSelected = selectedCourse?.id === course.id;
          const percent = course.total_topics > 0
            ? Math.round((course.studied_topics / course.total_topics) * 100)
            : 0;

          return (
            <div
              key={course.id}
              onClick={() => onSelectCourse(course)}
              className={`cursor-pointer rounded-xl p-5 border transition-all duration-200 bg-white/90 hover:bg-white shadow-xs hover:shadow-md flex flex-col justify-between ${
                isSelected
                  ? 'border-[#8B5A2B] ring-2 ring-[#8B5A2B]/20 bg-amber-50/30'
                  : 'border-[#E2D9C8] hover:border-[#CBD5E1]'
              }`}
            >
              <div>
                {/* Header: Code & Color Badge */}
                <div className="flex items-center justify-between mb-3">
                  <span
                    className="text-xs font-bold px-2.5 py-1 rounded-md text-white shadow-xs"
                    style={{ backgroundColor: course.color || '#8B5A2B' }}
                  >
                    {course.code}
                  </span>
                  <span className="text-[11px] text-ink-pencil font-medium">
                    {course.total_documents} documents
                  </span>
                </div>

                <h3 className="font-sans text-base font-bold text-ink-black mb-1 line-clamp-1">
                  {course.title}
                </h3>
                <p className="text-xs text-ink-pen/80 line-clamp-2 mb-4 font-serif leading-relaxed">
                  {course.description}
                </p>
              </div>

              <div>
                {/* Progress Bar */}
                <div className="mb-3">
                  <div className="flex justify-between text-[11px] font-sans text-ink-pencil mb-1">
                    <span>Course Readiness</span>
                    <span className="font-bold text-ink-black">{percent}%</span>
                  </div>
                  <div className="w-full h-2 bg-[#EFE6D5] rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{
                        width: `${percent}%`,
                        backgroundColor: course.color || '#8B5A2B'
                      }}
                    />
                  </div>
                </div>

                {/* Footer Stats */}
                <div className="flex items-center justify-between pt-3 border-t border-[#F4EEE0] text-xs font-sans text-ink-pencil">
                  <span>{course.total_topics} topics</span>
                  <span className="flex items-center gap-1 text-[#8B5A2B] font-semibold">
                    <span>Open Notebook</span>
                    <ChevronRight className="w-3.5 h-3.5" />
                  </span>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      {/* Selected Course Topics Detail */}
      {selectedCourse && courseDetail && (
        <div className="bg-[#FAF6EE] p-6 rounded-xl border border-[#E2D9C8] space-y-5 shadow-xs">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-[#E2D9C8] pb-4">
            <div>
              <span className="text-xs font-bold text-[#8B5A2B] uppercase tracking-wider font-sans">
                Active Course Notebook
              </span>
              <h3 className="font-handwriting text-3xl font-bold text-ink-black">
                {selectedCourse.code}: {selectedCourse.title}
              </h3>
            </div>
            <div className="text-xs font-sans text-ink-pencil">
              {courseDetail.topics.length} Lecture Topics Found
            </div>
          </div>

          {/* Topics List */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {courseDetail.topics.map((t, idx) => (
              <div
                key={t.id}
                onClick={() => onSelectTopic(t.id)}
                className="cursor-pointer bg-white p-4 rounded-lg border border-[#E2D9C8] hover:border-[#8B5A2B] hover:shadow-xs transition flex items-center justify-between group"
              >
                <div className="flex items-center gap-3">
                  <div className="w-7 h-7 rounded-full bg-[#EFE6D5] text-[#8B5A2B] font-bold text-xs flex items-center justify-center shrink-0">
                    {idx + 1}
                  </div>
                  <div>
                    <h4 className="text-sm font-bold text-ink-black group-hover:text-[#8B5A2B] transition line-clamp-1 font-sans">
                      {t.title}
                    </h4>
                    <div className="flex items-center gap-2 mt-0.5 text-[11px] text-ink-pencil font-sans">
                      <span className="capitalize">{t.status.replace('_', ' ')}</span>
                      {t.mastery_score > 0 && (
                        <span className="text-emerald-700 font-bold">• {t.mastery_score}% score</span>
                      )}
                    </div>
                  </div>
                </div>

                <div className="flex items-center gap-1.5 shrink-0">
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      onSelectTopic(t.id, true);
                    }}
                    className="px-2.5 py-1 bg-[#EFE6D5] hover:bg-[#E2D9C8] text-ink-black text-xs font-semibold rounded-md transition cursor-pointer"
                    title="Open PDF / Slide / DOCX in PDFs Reader"
                  >
                    Read PDF
                  </button>
                  <button
                    type="button"
                    onClick={(e) => {
                      e.stopPropagation();
                      onSelectTopic(t.id, false);
                    }}
                    className="px-2.5 py-1 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-semibold rounded-md transition shadow-xs cursor-pointer"
                  >
                    Notebook
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
