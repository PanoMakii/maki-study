import React from 'react';
import { Mistake } from '../types';
import { AlertCircle, RotateCcw, CheckCircle, BookOpen } from 'lucide-react';

interface MistakesViewProps {
  mistakes: Mistake[];
  onResolveMistake: (mistakeId: string) => void;
  onOpenTopic: (topicId: string) => void;
}

export const MistakesView: React.FC<MistakesViewProps> = ({
  mistakes,
  onResolveMistake,
  onOpenTopic
}) => {
  const unresolved = mistakes.filter(m => !m.is_resolved);
  const resolved = mistakes.filter(m => m.is_resolved);

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 space-y-6">
      {/* Header Banner */}
      <div className="bg-[#FAF6EE] p-6 rounded-xl border border-[#E2D9C8] shadow-xs">
        <div>
          <h2 className="font-handwriting text-3xl font-bold text-ink-black">
            My Mistakes Notebook
          </h2>
          <p className="text-xs text-ink-pencil font-sans">
            Questions answered incorrectly during quizzes and exams are saved here automatically for targeted revision.
          </p>
        </div>
      </div>

      {/* Unresolved Mistakes */}
      <div className="space-y-4">
        <h3 className="font-sans text-sm font-bold text-ink-black flex items-center justify-between border-b border-[#E2D9C8] pb-2">
          <span>Active Weak Points ({unresolved.length})</span>
          <span className="text-xs text-ink-pencil font-normal">Review before exam day</span>
        </h3>

        {unresolved.length === 0 ? (
          <div className="p-8 bg-white rounded-xl border border-emerald-200 text-center text-emerald-800">
            <CheckCircle className="w-8 h-8 mx-auto mb-2 text-emerald-600" />
            <p className="font-handwriting text-2xl font-bold">No Unresolved Mistakes!</p>
            <p className="text-xs font-sans text-emerald-700">Great job! All quiz questions attempted so far have been answered correctly or resolved.</p>
          </div>
        ) : (
          unresolved.map((m) => (
            <div key={m.id} className="bg-white p-5 rounded-xl border border-red-200 shadow-xs space-y-3">
              <div className="flex items-center justify-between text-xs font-sans">
                <div className="flex items-center gap-2">
                  <span className="font-bold px-2 py-0.5 rounded-md bg-stone-100 text-stone-800">
                    {m.course_code}
                  </span>
                  <span className="text-ink-pencil">•</span>
                  <span className="font-medium text-ink-pencil">{m.topic_title}</span>
                </div>
                <span className="text-[10px] px-2 py-0.5 rounded-full bg-red-50 text-red-700 font-bold border border-red-200">
                  Failed {m.mistake_count} time{m.mistake_count > 1 ? 's' : ''}
                </span>
              </div>

              <p className="font-serif text-sm font-bold text-ink-black">
                {m.question_text}
              </p>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs font-sans bg-[#FAF6EE] p-3 rounded-lg border border-[#E2D9C8]">
                <div>
                  <span className="text-ink-red font-semibold">Your Last Answer: </span>
                  <span className="font-serif text-ink-pen">{m.user_last_answer || '(Blank)'}</span>
                </div>
                <div>
                  <span className="text-emerald-700 font-semibold">Correct Answer: </span>
                  <span className="font-serif text-ink-pen">{m.correct_answer}</span>
                </div>
              </div>

              <div className="text-xs font-serif text-ink-pencil bg-stone-50 p-2.5 rounded-md border border-stone-200">
                <span className="font-sans font-bold text-ink-black">Explanation: </span>
                {m.explanation}
              </div>

              <div className="flex items-center justify-between pt-2">
                <button
                  onClick={() => onOpenTopic(m.topic_id)}
                  className="text-xs font-semibold text-[#8B5A2B] hover:underline flex items-center gap-1 font-sans"
                >
                  <BookOpen className="w-3.5 h-3.5" />
                  Review Topic Notes
                </button>

                <button
                  onClick={() => onResolveMistake(m.id)}
                  className="px-3 py-1.5 bg-emerald-700 hover:bg-emerald-800 text-white text-xs font-bold rounded-md shadow-xs transition flex items-center gap-1 font-sans"
                >
                  <CheckCircle className="w-3.5 h-3.5" />
                  Mark Resolved
                </button>
              </div>
            </div>
          ))
        )}
      </div>

      {/* Resolved Mistakes */}
      {resolved.length > 0 && (
        <div className="pt-6 border-t border-[#E2D9C8] space-y-3 opacity-70">
          <h4 className="font-sans text-xs font-bold text-ink-pencil uppercase tracking-wider">
            Resolved Mistakes ({resolved.length})
          </h4>
          <div className="space-y-2">
            {resolved.map(r => (
              <div key={r.id} className="p-3 bg-white/70 rounded-lg border border-[#E2D9C8] text-xs font-sans flex items-center justify-between">
                <span className="font-medium text-ink-black line-clamp-1">{r.question_text}</span>
                <span className="text-emerald-700 font-bold shrink-0">✓ Resolved</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
