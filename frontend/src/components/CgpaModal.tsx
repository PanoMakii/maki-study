import React, { useState, useEffect } from 'react';
import { CgpaForecast } from '../types';
import * as api from '../api';
import { Award, AlertTriangle, Download, X, CheckCircle2, TrendingUp, BookOpen, Layers } from 'lucide-react';

interface CgpaModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const CgpaModal: React.FC<CgpaModalProps> = ({ isOpen, onClose }) => {
  const [forecast, setForecast] = useState<CgpaForecast | null>(null);
  const [loading, setLoading] = useState<boolean>(false);

  useEffect(() => {
    if (isOpen) {
      loadForecast();
    }
  }, [isOpen]);

  // ESC key to close
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && isOpen) {
        onClose();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  const loadForecast = async () => {
    setLoading(true);
    try {
      const data = await api.fetchCgpaForecast();
      setForecast(data);
    } catch (e) {
      console.error('Failed to load CGPA forecast', e);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadAnki = () => {
    window.open(api.getAnkiExportUrl(), '_blank');
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-3 sm:p-4 overflow-y-auto">
      <div className="relative w-full max-w-3xl bg-[#FAF6EE] rounded-3xl border border-[#E2D9C8] shadow-2xl p-6 sm:p-8 space-y-6 my-8 max-h-[90vh] overflow-y-auto">
        {/* Close Button */}
        <button
          onClick={onClose}
          className="absolute top-5 right-5 p-2 rounded-xl text-ink-pencil hover:text-ink-black hover:bg-[#EFE6D5] transition cursor-pointer"
        >
          <X className="w-5 h-5" />
        </button>

        {/* Modal Header */}
        <div className="space-y-1 border-b border-[#E2D9C8] pb-4 pr-10">
          <div className="inline-flex items-center gap-1.5 text-xs font-bold text-[#8B5A2B] bg-[#EFE6D5] px-3 py-1 rounded-full uppercase tracking-wider">
            <Award className="w-3.5 h-3.5" />
            <span>Academic Performance Matrix</span>
          </div>
          <h2 className="font-handwriting text-3xl sm:text-4xl font-bold text-ink-black">
            Target CGPA & Degree Forecaster
          </h2>
          <p className="text-xs text-ink-pencil font-sans">
            Standard Nigerian University 5.0 CGPA scale with weighted credit units (A=5, B=4, C=3, D=2, F=0).
          </p>
        </div>

        {loading ? (
          <div className="py-16 text-center space-y-3">
            <div className="w-8 h-8 border-3 border-[#8B5A2B] border-t-transparent rounded-full animate-spin mx-auto" />
            <p className="text-xs text-ink-pencil font-sans">Computing weighted course projections...</p>
          </div>
        ) : forecast ? (
          <div className="space-y-6">
            {/* Projected CGPA Spotlight Card */}
            <div className="bg-white p-5 rounded-2xl border border-[#CBD5E1] shadow-xs flex flex-col sm:flex-row items-center justify-between gap-4">
              <div className="space-y-1 text-center sm:text-left">
                <span className="text-xs font-bold text-ink-pencil uppercase tracking-wider">
                  Projected Degree Classification
                </span>
                <div className="text-2xl font-bold text-ink-black font-serif">
                  {forecast.degree_class}
                </div>
                <div className="text-xs text-ink-pencil">
                  Total Tracked Units: <strong className="text-ink-black">{forecast.total_credits} Credit Units</strong>
                </div>
              </div>

              {/* CGPA Badge */}
              <div className="flex flex-col items-center justify-center px-6 py-3 rounded-2xl bg-[#FAF6EE] border border-[#E2D9C8] min-w-[140px]">
                <div className="text-4xl font-bold font-mono text-[#8B5A2B]">
                  {forecast.cgpa.toFixed(2)}
                </div>
                <div className="text-[11px] font-bold text-ink-pencil uppercase tracking-wider">
                  out of 5.00
                </div>
              </div>
            </div>

            {/* Risk Course Alert */}
            {forecast.risk_courses.length > 0 && (
              <div className="bg-amber-50/80 border border-amber-300 p-4 rounded-xl flex items-start gap-3 text-amber-900 text-xs">
                <AlertTriangle className="w-5 h-5 text-amber-700 flex-shrink-0 mt-0.5" />
                <div className="space-y-1">
                  <div className="font-bold">Urgent Revision Recommended:</div>
                  <div>
                    The following courses have projected scores below 60% (Credit mark):{' '}
                    <span className="font-mono font-bold text-amber-950">
                      {forecast.risk_courses.join(', ')}
                    </span>
                    . Prioritize their past questions and flashcards to lift overall degree standing!
                  </div>
                </div>
              </div>
            )}

            {/* Course-by-Course Breakdown Matrix */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-ink-pencil uppercase tracking-wider">
                  Course Grade Projections
                </span>
                <span className="text-xs text-ink-pencil font-serif italic">
                  Grading: A (&ge;70%), B (60-69%), C (50-59%), D (45-49%), F (&lt;45%)
                </span>
              </div>

              <div className="bg-white rounded-2xl border border-[#CBD5E1] overflow-hidden">
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-[#FAF6EE] border-b border-[#E2D9C8] text-ink-pencil uppercase tracking-wider font-bold">
                      <tr>
                        <th className="py-2.5 px-3">Course</th>
                        <th className="py-2.5 px-3 text-center">Units</th>
                        <th className="py-2.5 px-3 text-center">Topics</th>
                        <th className="py-2.5 px-3 text-right">Projected</th>
                        <th className="py-2.5 px-3 text-center">Grade</th>
                        <th className="py-2.5 px-3">Status</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-[#E2D9C8]">
                      {forecast.courses.map(crs => (
                        <tr key={crs.course_id} className="hover:bg-[#FAF6EE]/50 transition">
                          <td className="py-2.5 px-3 font-semibold text-ink-black">
                            <span className="font-mono font-bold" style={{ color: crs.color }}>{crs.code}</span>
                            <span className="text-[11px] text-ink-pencil block truncate max-w-[180px]">{crs.title}</span>
                          </td>
                          <td className="py-2.5 px-3 text-center font-mono font-semibold text-ink-pencil">
                            {crs.credit_units}
                          </td>
                          <td className="py-2.5 px-3 text-center text-ink-pencil">
                            {crs.completed_topics}/{crs.total_topics}
                          </td>
                          <td className="py-2.5 px-3 text-right font-mono font-bold text-ink-black">
                            {crs.projected_score}%
                          </td>
                          <td className="py-2.5 px-3 text-center">
                            <span className={`inline-block px-2 py-0.5 rounded text-xs font-mono font-bold ${
                              crs.grade_letter === 'A' ? 'bg-emerald-100 text-emerald-800' :
                              crs.grade_letter === 'B' ? 'bg-blue-100 text-blue-800' :
                              crs.grade_letter === 'C' ? 'bg-amber-100 text-amber-800' : 'bg-rose-100 text-rose-800'
                            }`}>
                              {crs.grade_letter} ({crs.grade_point.toFixed(1)})
                            </span>
                          </td>
                          <td className="py-2.5 px-3 text-[11px] text-ink-pencil">
                            {crs.status}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>

            {/* Offline Mobile Flashcard Export Banner (Anki) */}
            <div className="bg-[#FAF6EE] p-5 rounded-2xl border border-[#E2D9C8] flex flex-col sm:flex-row items-center justify-between gap-4">
              <div className="space-y-1 text-center sm:text-left">
                <div className="flex items-center gap-2 justify-center sm:justify-start">
                  <Layers className="w-4 h-4 text-[#8B5A2B]" />
                  <span className="text-xs font-bold text-ink-black uppercase tracking-wider">
                    Study Anywhere on Mobile
                  </span>
                </div>
                <p className="text-xs text-ink-pencil font-sans max-w-md">
                  Export all 107 Spaced Repetition flashcards and 450 past questions into a formatted Anki deck for offline review on your phone.
                </p>
              </div>

              <button
                onClick={handleDownloadAnki}
                className="px-5 py-2.5 rounded-xl bg-[#8B5A2B] text-white text-xs font-bold hover:bg-[#724820] shadow-sm transition flex items-center gap-2 cursor-pointer flex-shrink-0"
              >
                <Download className="w-4 h-4" />
                <span>Export Anki Deck (.txt)</span>
              </button>
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
};