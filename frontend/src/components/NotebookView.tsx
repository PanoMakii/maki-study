import React from 'react';
import { Lesson, Topic } from '../types';

interface NotebookViewProps {
  lesson: Lesson | null;
  topic: Topic | null;
  loading: boolean;
  onUpdateStatus: (topicId: string, status: string) => void;
  onOpenExaminer: () => void;
  onChangeTopic?: () => void;
}

export const NotebookView: React.FC<NotebookViewProps> = ({
  lesson,
  loading,
  onUpdateStatus,
  onOpenExaminer,
  onChangeTopic
}) => {
  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center p-16 space-y-4">
        <div className="w-12 h-12 border-4 border-[#8B5A2B] border-t-transparent rounded-full animate-spin"></div>
        <div className="font-handwriting text-2xl text-ink-pen">Opening your study notebook...</div>
        <p className="text-xs text-ink-pencil">Preparing lecturer-grounded lesson and notes</p>
      </div>
    );
  }

  if (!lesson) {
    return (
      <div className="p-12 text-center text-ink-pencil">
        <p className="font-handwriting text-2xl text-ink-black mb-2">No lesson selected yet</p>
        <p className="text-sm">Choose a course and topic to open your handwritten study notebook.</p>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto py-6 px-2 sm:px-4">
      {/* Top Controls Bar: Strictly Notebook & AI Oral Viva */}
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4 bg-white/80 backdrop-blur-xs p-3 rounded-lg border border-[#E2D9C8] shadow-xs">
        <div className="flex items-center gap-2">
          <span className="px-2.5 py-1 text-xs font-bold rounded-md bg-[#8B5A2B] text-white">
            {lesson.course_code || 'COURSE'}
          </span>
          <span className="text-xs text-ink-pencil hidden sm:inline">•</span>
          <span className="text-xs text-ink-pencil font-medium hidden sm:inline truncate max-w-[240px]">
            {lesson.course_title}
          </span>
          {onChangeTopic && (
            <button
              onClick={onChangeTopic}
              className="text-xs text-[#8B5A2B] hover:underline font-sans font-semibold ml-1 cursor-pointer"
            >
              (Browse Topics)
            </button>
          )}
        </div>

        {/* Notebook & Oral Viva Only */}
        <div className="flex items-center gap-2">
          <span className="px-3 py-1.5 rounded-md bg-[#EFE6D5] border border-[#E2D9C8] text-xs font-bold text-ink-black font-sans">
            Notebook
          </span>
          <button
            onClick={onOpenExaminer}
            className="px-3.5 py-1.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-md shadow-xs transition cursor-pointer font-sans"
            title="Start Interactive AI Oral Viva Examination"
          >
            Oral Viva (AI)
          </button>
        </div>
      </div>

      {/* Physical Lined Academic Notebook Container */}
      <div className="relative flex rounded-xl overflow-hidden border border-[#D5CBB8] shadow-notebook notebook-page">
        <div className="hidden sm:block spiral-spine border-r border-[#CBD5E1] shrink-0" />

        <div className="flex-1 p-6 sm:p-12 sm:pl-16 min-h-[800px] text-ink-pen font-serif">
          <div className="border-b-2 border-ink-pen/20 pb-4 mb-6">
            <div className="flex items-center justify-between">
              <span className="font-sans text-[11px] uppercase tracking-wider text-ink-pencil font-semibold">
                Lesson Notebook • Page 1
              </span>
              {lesson.is_cached && (
                <span className="text-[10px] font-sans px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
                  ✓ Cached Locally
                </span>
              )}
            </div>
            <h1 className="font-handwriting text-3xl sm:text-5xl font-bold text-ink-black mt-2 leading-tight">
              {lesson.title}
            </h1>
          </div>

          <div className="space-y-8">
            {/* Introduction & Clinical Significance */}
            <div className="bg-[#FFFDF9]/80 p-5 rounded-lg border border-[#E2D9C8]/80 shadow-xs">
              <h3 className="font-handwriting text-2xl font-bold text-ink-black mb-1.5">
                1. Clinical Overview &amp; Significance
              </h3>
              <p className="text-base text-ink-pen leading-relaxed font-serif">
                {lesson.introduction}
              </p>
            </div>

            {/* Learning Objectives */}
            {lesson.learning_objectives && lesson.learning_objectives.length > 0 && (
              <div className="sticky-note p-4 rounded-md">
                <h4 className="font-handwriting text-xl font-bold text-amber-950 mb-2">
                  Examination Learning Objectives
                </h4>
                <ul className="list-disc list-inside space-y-1 text-xs sm:text-sm font-sans text-amber-900">
                  {lesson.learning_objectives.map((obj, i) => (
                    <li key={i}>{obj}</li>
                  ))}
                </ul>
              </div>
            )}

            {/* Foundation Concepts */}
            {lesson.foundation_concepts && (
              <div className="border-l-4 border-emerald-600 pl-4 py-1">
                <h3 className="font-handwriting text-2xl font-bold text-emerald-950 mb-1">
                  2. Foundational Concepts &amp; Terminology
                </h3>
                <p className="text-sm text-ink-pen font-serif leading-relaxed">
                  {lesson.foundation_concepts}
                </p>
              </div>
            )}

            {/* Detailed Academic Explanations */}
            <div>
              <h3 className="font-handwriting text-2xl font-bold text-ink-black mb-3 border-b border-ink-pen/10 pb-1">
                3. In-Depth Academic Study Notes
              </h3>
              <div className="prose prose-stone max-w-none font-serif text-ink-pen leading-relaxed space-y-4">
                {lesson.detailed_notes_markdown.split('\n\n').map((para, i) => {
                  if (para.startsWith('## ')) {
                    return (
                      <h4 key={i} className="font-handwriting text-2xl font-bold text-ink-blue mt-6 mb-2">
                        {para.replace('## ', '')}
                      </h4>
                    );
                  } else if (para.startsWith('# ')) {
                    return (
                      <h3 key={i} className="font-handwriting text-3xl font-bold text-ink-black mt-8 mb-3">
                        {para.replace('# ', '')}
                      </h3>
                    );
                  } else if (para.startsWith('- ') || para.startsWith('* ')) {
                    const items = para.split('\n').filter(Boolean);
                    return (
                      <ul key={i} className="list-disc list-inside space-y-1 text-sm font-sans pl-2">
                        {items.map((item, j) => (
                          <li key={j}>{item.replace(/^[-*]\s*/, '')}</li>
                        ))}
                      </ul>
                    );
                  } else {
                    return (
                      <p key={i} className="text-base text-ink-pen leading-relaxed">
                        {para}
                      </p>
                    );
                  }
                })}
              </div>
            </div>

            {/* Comparison & Classification Tables */}
            {lesson.comparisons_tables && lesson.comparisons_tables.length > 0 && (
              <div className="space-y-4">
                <h3 className="font-handwriting text-2xl font-bold text-ink-black mb-2">
                  4. Comparative Analysis &amp; Diagnostic Tables
                </h3>
                {lesson.comparisons_tables.map((tbl, tIdx) => (
                  <div key={tIdx} className="overflow-x-auto rounded-lg border border-[#D5CBB8] shadow-xs bg-white">
                    {tbl.title && (
                      <div className="bg-[#FAF6EE] px-4 py-2 font-handwriting text-lg font-bold text-ink-black border-b border-[#E2D9C8]">
                        {tbl.title}
                      </div>
                    )}
                    <table className="w-full text-xs font-sans">
                      <thead className="bg-[#EFE6D5]/80 text-ink-black font-semibold">
                        <tr>
                          {tbl.headers.map((h, hIdx) => (
                            <th key={hIdx} className="p-2.5 text-left border-b border-[#D5CBB8]">
                              {h}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-[#E2D9C8]">
                        {tbl.rows.map((row, rIdx) => (
                          <tr key={rIdx} className={rIdx % 2 === 0 ? 'bg-white' : 'bg-[#FAF6EE]/50'}>
                            {row.map((cell, cIdx) => (
                              <td key={cIdx} className="p-2.5 text-ink-pen align-top">
                                {cell}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ))}
              </div>
            )}

            {/* High-Yield Examination Points */}
            <div className="bg-[#FEF08A]/30 p-5 rounded-lg border border-amber-300">
              <h3 className="font-handwriting text-2xl font-bold text-red-800 mb-2">
                5. High-Yield Examination Points &amp; Pitfalls
              </h3>
              <ul className="space-y-2 font-sans text-xs sm:text-sm text-ink-black">
                {lesson.exam_focus_points.map((pt, i) => (
                  <li key={i} className="flex items-start gap-2">
                    <span className="text-red-600 font-bold">•</span>
                    <span>{pt}</span>
                  </li>
                ))}
              </ul>
            </div>

            {/* Source Attribution */}
            <div className="pt-4 border-t border-[#E2D9C8] text-xs font-sans text-ink-pencil flex flex-col sm:flex-row sm:items-center justify-between gap-2">
              <div>
                <span className="font-semibold text-ink-black">Primary Sources Cited: </span>
                {lesson.source_references.join(' • ')}
              </div>
              <div>Curriculum: Medical Radiography</div>
            </div>

            {/* Completion & Oral Viva Action */}
            <div className="bg-[#FAF6EE] p-5 rounded-xl border border-[#E2D9C8] flex flex-col sm:flex-row items-center justify-between gap-4 mt-8">
              <div>
                <h4 className="font-handwriting text-2xl font-bold text-ink-black">Finished Studying This Topic?</h4>
                <p className="text-xs text-ink-pencil font-sans">
                  Mark as studied or test your spoken recall with the AI Oral Viva examiner.
                </p>
              </div>
              <div className="flex items-center gap-2 w-full sm:w-auto">
                <button
                  onClick={() => onUpdateStatus(lesson.topic_id, 'studied')}
                  className="flex-1 sm:flex-none px-4 py-2 border border-emerald-600 text-emerald-800 hover:bg-emerald-50 text-xs font-bold rounded-lg transition cursor-pointer"
                >
                  ✓ Mark as Studied
                </button>
                <button
                  onClick={onOpenExaminer}
                  className="flex-1 sm:flex-none px-5 py-2.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-lg shadow-md transition flex items-center justify-center cursor-pointer"
                >
                  Oral Viva (AI)
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
