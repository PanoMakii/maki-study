import React, { useState } from 'react';
import { StudyPlanItem } from '../types';
import { Calendar, CheckSquare, Clock, BookOpen, AlertCircle, RotateCcw } from 'lucide-react';

interface PlannerViewProps {
  plan: StudyPlanItem[];
  onToggleSession: (planId: string) => void;
  onOpenTopic: (topicId: string) => void;
  onRecalculatePlan?: (examDate: string) => Promise<void>;
}

export const PlannerView: React.FC<PlannerViewProps> = ({
  plan,
  onToggleSession,
  onOpenTopic,
  onRecalculatePlan
}) => {
  const completed = plan.filter(p => p.status === 'completed').length;
  const total = plan.length;
  const progress = total > 0 ? Math.round((completed / total) * 100) : 0;

  // Calculate default exam date (21 days from now, or latest in plan)
  const defaultDate = (() => {
    if (plan.length > 0) {
      const dates = plan.map(p => p.scheduled_date).sort();
      return dates[dates.length - 1];
    }
    const d = new Date();
    d.setDate(d.getDate() + 21);
    return d.toISOString().split('T')[0];
  })();

  const [examDate, setExamDate] = useState<string>(defaultDate);
  const [isRecalculating, setIsRecalculating] = useState<boolean>(false);

  // Days remaining calculation
  const daysRemaining = (() => {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const target = new Date(examDate);
    target.setHours(0, 0, 0, 0);
    const diff = Math.ceil((target.getTime() - today.getTime()) / (1000 * 60 * 60 * 24));
    return Math.max(0, diff);
  })();

  const handleRecalculate = async () => {
    if (!onRecalculatePlan) return;
    try {
      setIsRecalculating(true);
      await onRecalculatePlan(examDate);
    } catch (e) {
      console.error('Failed to recalculate study plan', e);
      alert('Failed to recalculate schedule.');
    } finally {
      setIsRecalculating(false);
    }
  };

  // Group plan by date
  const groupedByDate: Record<string, StudyPlanItem[]> = {};
  plan.forEach(item => {
    if (!groupedByDate[item.scheduled_date]) {
      groupedByDate[item.scheduled_date] = [];
    }
    groupedByDate[item.scheduled_date].push(item);
  });

  return (
    <div className="max-w-4xl mx-auto py-8 px-4 space-y-6">
      {/* Header Banner */}
      <div className="bg-[#FAF6EE] p-6 rounded-2xl border border-[#E2D9C8] shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h2 className="font-handwriting text-3xl font-bold text-ink-black mb-1">
            Examination Countdown &amp; Repetition Planner
          </h2>
          <p className="text-xs text-ink-pencil font-sans">
            Intelligently distributes your radiography courses and topics across your remaining days for peak examination readiness.
          </p>
        </div>

        <div className="bg-white p-3.5 rounded-xl border border-[#E2D9C8] shrink-0 text-right">
          <div className="text-[10px] text-ink-pencil font-medium uppercase">Preparation Progress</div>
          <div className="text-sm font-bold text-ink-black">{completed} / {total} sessions ({progress}%)</div>
        </div>
      </div>

      {/* Exam Date Customizer Card */}
      <div className="bg-white p-5 rounded-2xl border border-[#E2D9C8] shadow-xs flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-[#8B5A2B]/10 text-[#8B5A2B] flex items-center justify-center shrink-0">
            <Calendar className="w-5 h-5" />
          </div>
          <div>
            <div className="text-xs font-bold text-ink-black">Target Examination Start Date</div>
            <div className="text-[11px] text-ink-pencil">
              {daysRemaining} day{daysRemaining !== 1 ? 's' : ''} remaining until your university examinations begin.
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <input
            type="date"
            value={examDate}
            onChange={e => setExamDate(e.target.value)}
            className="px-3 py-1.5 bg-[#FAF6EE] border border-[#CBD5E1] rounded-xl text-xs font-bold text-ink-black focus:outline-none focus:ring-2 focus:ring-[#8B5A2B]"
          />

          {onRecalculatePlan && (
            <button
              onClick={handleRecalculate}
              disabled={isRecalculating}
              className="px-4 py-1.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-xl shadow-xs transition flex items-center gap-1.5 disabled:opacity-50"
            >
              <RotateCcw className={`w-3.5 h-3.5 ${isRecalculating ? 'animate-spin' : ''}`} />
              <span>{isRecalculating ? 'Recalculating...' : 'Recalculate'}</span>
            </button>
          )}
        </div>
      </div>

      {/* Timeline Days List */}
      <div className="space-y-6">
        {Object.entries(groupedByDate).map(([dateStr, items], dayIdx) => {
          const dateObj = new Date(dateStr);
          const formattedDate = dateObj.toLocaleDateString('en-US', {
            weekday: 'short',
            month: 'short',
            day: 'numeric'
          });

          return (
            <div key={dateStr} className="bg-white rounded-2xl border border-[#E2D9C8] overflow-hidden shadow-xs">
              {/* Day Header */}
              <div className="bg-[#FAF6EE] px-5 py-3 border-b border-[#E2D9C8] flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Calendar className="w-4 h-4 text-[#8B5A2B]" />
                  <span className="font-bold text-xs text-ink-black uppercase tracking-wider font-sans">
                    Day {dayIdx + 1} • {formattedDate}
                  </span>
                </div>
                <span className="text-[11px] text-ink-pencil font-sans">
                  {items.length} study session{items.length > 1 ? 's' : ''}
                </span>
              </div>

              {/* Sessions in this day */}
              <div className="divide-y divide-[#F4EEE0] p-2">
                {items.map(item => {
                  const isDone = item.status === 'completed';
                  return (
                    <div
                      key={item.id}
                      className={`p-3 rounded-xl flex items-center justify-between gap-3 transition ${
                        isDone ? 'bg-emerald-50/40 opacity-75' : 'hover:bg-[#FAF6EE]/50'
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <button
                          onClick={() => onToggleSession(item.id)}
                          className={`w-5 h-5 rounded-md border flex items-center justify-center transition ${
                            isDone ? 'bg-emerald-600 border-emerald-600 text-white' : 'border-[#CBD5E1] bg-white'
                          }`}
                        >
                          {isDone && <CheckSquare className="w-3.5 h-3.5" />}
                        </button>

                        <div>
                          <div className="flex items-center gap-2">
                            <span
                              className="text-[10px] font-bold px-1.5 py-0.2 rounded text-white"
                              style={{ backgroundColor: item.course_color || '#8B5A2B' }}
                            >
                              {item.course_code}
                            </span>
                            <span className={`text-xs sm:text-sm font-bold font-sans ${isDone ? 'line-through text-ink-pencil' : 'text-ink-black'}`}>
                              {item.topic_title}
                            </span>
                          </div>
                          <div className="text-[10px] text-ink-pencil font-sans mt-0.5 flex items-center gap-2">
                            <span className="capitalize">{item.session_type.replace('_', ' ')}</span>
                            <span>•</span>
                            <span>{item.duration_minutes} mins</span>
                          </div>
                        </div>
                      </div>

                      <button
                        onClick={() => onOpenTopic(item.topic_id)}
                        className="px-3 py-1 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-semibold rounded-md shadow-xs transition shrink-0"
                      >
                        Study
                      </button>
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
