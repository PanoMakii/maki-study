import React, { useEffect, useState } from 'react';
import { Course, CramSheet } from '../types';
import * as api from '../api';

interface CramSheetViewProps {
  courses: Course[];
  onOpenTopic: (topicId: string) => void;
}

export const CramSheetView: React.FC<CramSheetViewProps> = ({ courses, onOpenTopic }) => {
  const [sheets, setSheets] = useState<CramSheet[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCourse, setSelectedCourse] = useState<string>('all');

  useEffect(() => {
    setLoading(true);
    api.fetchCramSheets()
      .then(data => setSheets(data))
      .finally(() => setLoading(false));
  }, []);

  const filtered = sheets.filter(s => selectedCourse === 'all' || s.course_id === selectedCourse);

  return (
    <div className="max-w-5xl mx-auto py-6 px-4 space-y-6">
      <div className="bg-[#FAF6EE] p-6 rounded-xl border border-[#E2D9C8] flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="font-handwriting text-3xl font-bold text-ink-black">
            High-Yield Exam Cram Sheets
          </h2>
          <p className="text-xs text-ink-pencil font-sans">
            Rapid pre-exam revision summaries and must-know bullet points across all radiography and medical science topics.
          </p>
        </div>

        <select
          value={selectedCourse}
          onChange={e => setSelectedCourse(e.target.value)}
          className="bg-white border border-[#CBD5E1] rounded-lg px-3 py-2 text-xs font-semibold text-ink-black"
        >
          <option value="all">All Courses ({sheets.length} sheets)</option>
          {courses.filter(c => c.id !== 'course_all').map(c => (
            <option key={c.id} value={c.id}>{c.code} — {c.title}</option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="p-12 text-center text-xs text-ink-pencil">Loading cram sheets...</div>
      ) : (
        <div className="space-y-4">
          {filtered.map(sheet => (
            <div key={sheet.topic_id} className="bg-white p-6 rounded-xl border border-[#E2D9C8] shadow-xs space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-[#F4EEE0] pb-3">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-bold px-2.5 py-0.5 rounded bg-[#8B5A2B] text-white">
                    {sheet.course_code}
                  </span>
                  <h3 className="font-handwriting text-2xl font-bold text-ink-black">
                    {sheet.title}
                  </h3>
                </div>
                <button
                  onClick={() => onOpenTopic(sheet.topic_id)}
                  className="text-xs font-bold text-[#8B5A2B] hover:underline cursor-pointer font-sans"
                >
                  Open in Notebook →
                </button>
              </div>

              <div className="p-4 rounded-lg bg-[#FEF08A]/35 border border-amber-200 text-xs sm:text-sm font-serif text-ink-black leading-relaxed">
                {sheet.quick_revision_summary}
              </div>

              {sheet.exam_focus_points && sheet.exam_focus_points.length > 0 && (
                <div className="space-y-2">
                  <div className="text-[11px] font-bold uppercase tracking-wider text-ink-pencil font-sans">
                    Key Exam Takeaways
                  </div>
                  <ul className="space-y-1.5 text-xs font-sans text-ink-pen">
                    {sheet.exam_focus_points.map((pt, idx) => (
                      <li key={idx} className="flex items-start gap-2">
                        <span className="w-4 h-4 rounded-full bg-[#EFE6D5] text-[#8B5A2B] font-bold text-[10px] flex items-center justify-center shrink-0 mt-0.5">
                          {idx + 1}
                        </span>
                        <span className="leading-relaxed">{pt}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
