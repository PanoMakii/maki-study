import React, { useState, useEffect } from 'react';
import { Course, DiagramItem } from '../types';
import * as api from '../api';
import { Image, Search, BookOpen, ZoomIn, X, ExternalLink, Filter } from 'lucide-react';

interface DiagramsViewProps {
  courses: Course[];
  onOpenTopic: (topicId: string) => void;
}

export const DiagramsView: React.FC<DiagramsViewProps> = ({ courses, onOpenTopic }) => {
  const [diagrams, setDiagrams] = useState<DiagramItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [selectedCourseId, setSelectedCourseId] = useState<string>('all');
  const [searchQuery, setSearchQuery] = useState<string>('');
  const [activeDiagram, setActiveDiagram] = useState<DiagramItem | null>(null);

  useEffect(() => {
    loadDiagrams();
  }, [selectedCourseId]);

  const loadDiagrams = async () => {
    try {
      setLoading(true);
      const data = await api.fetchDiagrams(selectedCourseId);
      setDiagrams(data);
    } catch (e) {
      console.error('Failed to load diagrams', e);
    } finally {
      setLoading(false);
    }
  };

  const filteredDiagrams = diagrams.filter(d => {
    if (!searchQuery.trim()) return true;
    const q = searchQuery.toLowerCase();
    return (
      d.title.toLowerCase().includes(q) ||
      (d.caption && d.caption.toLowerCase().includes(q)) ||
      d.course_code.toLowerCase().includes(q) ||
      d.topic_title.toLowerCase().includes(q)
    );
  });

  return (
    <div className="max-w-6xl mx-auto py-8 px-4 space-y-6">
      {/* Header Banner */}
      <div className="bg-[#FAF6EE] p-6 sm:p-8 rounded-2xl border border-[#E2D9C8] shadow-sm flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
        <div className="space-y-2 max-w-2xl">
          <div className="inline-flex items-center px-3 py-1 bg-[#8B5A2B]/10 text-[#8B5A2B] rounded-full text-xs font-bold uppercase tracking-wider">
            <span>Visual Atlas</span>
          </div>
          <h1 className="font-handwriting text-3xl sm:text-4xl font-bold text-ink-black">
            Anatomical &amp; Clinical Visual Diagrams
          </h1>
          <p className="text-sm text-ink-pencil font-sans leading-relaxed">
            High-yield anatomical charts, radiographic positioning schematics, sarcomere ultrastructure, and embryological cross-sections extracted directly from your course materials.
          </p>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E2D9C8] shadow-xs text-center min-w-[150px]">
          <div className="text-2xl font-bold text-[#8B5A2B]">{diagrams.length}</div>
          <div className="text-xs text-ink-pencil font-medium">Curated Diagrams</div>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-white p-4 rounded-2xl border border-[#E2D9C8] shadow-xs flex flex-col sm:flex-row items-center justify-between gap-3">
        {/* Course Filter Pills */}
        <div className="flex items-center gap-1.5 overflow-x-auto w-full sm:w-auto scrollbar-none pb-1 sm:pb-0">
          <button
            onClick={() => setSelectedCourseId('all')}
            className={`px-3 py-1.5 text-xs font-bold rounded-xl border transition whitespace-nowrap ${
              selectedCourseId === 'all'
                ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                : 'bg-[#FAF6EE] text-ink-black border-[#CBD5E1] hover:bg-[#F4EEE0]'
            }`}
          >
            All Disciplines
          </button>
          {courses.filter(c => c.id !== 'course_all').map(c => (
            <button
              key={c.id}
              onClick={() => setSelectedCourseId(c.id)}
              className={`px-3 py-1.5 text-xs font-bold rounded-xl border transition whitespace-nowrap ${
                selectedCourseId === c.id
                  ? 'bg-[#8B5A2B] text-white border-[#8B5A2B]'
                  : 'bg-[#FAF6EE] text-ink-black border-[#CBD5E1] hover:bg-[#F4EEE0]'
              }`}
            >
              {c.code}
            </button>
          ))}
        </div>

        {/* Search input */}
        <div className="relative w-full sm:w-72">
          <Search className="w-4 h-4 text-ink-pencil absolute left-3 top-2.5" />
          <input
            type="text"
            value={searchQuery}
            onChange={e => setSearchQuery(e.target.value)}
            placeholder="Search diagrams & charts..."
            className="w-full pl-9 pr-3.5 py-1.5 bg-[#FAF6EE] border border-[#CBD5E1] rounded-xl text-xs font-medium text-ink-black focus:outline-none focus:ring-2 focus:ring-[#8B5A2B]"
          />
        </div>
      </div>

      {/* Diagrams Grid */}
      {loading ? (
        <div className="text-center py-16 text-xs text-ink-pencil">
          Loading visual atlas...
        </div>
      ) : filteredDiagrams.length === 0 ? (
        <div className="text-center py-16 text-xs text-ink-pencil border border-dashed border-[#E2D9C8] rounded-2xl bg-white">
          No diagrams found matching your filter.
        </div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-6">
          {filteredDiagrams.map(diag => (
            <div
              key={diag.id}
              onClick={() => setActiveDiagram(diag)}
              className="group bg-white rounded-2xl border border-[#E2D9C8] overflow-hidden shadow-xs hover:shadow-md transition flex flex-col justify-between cursor-pointer"
            >
              <div className="relative bg-[#FAF6EE] aspect-4/3 flex items-center justify-center overflow-hidden border-b border-[#E2D9C8] p-2">
                <img
                  src={diag.file_path}
                  alt={diag.title}
                  className="max-h-full max-w-full object-contain group-hover:scale-105 transition duration-300"
                  loading="lazy"
                />
                <div className="absolute inset-0 bg-black/30 opacity-0 group-hover:opacity-100 transition flex items-center justify-center text-white gap-2 font-bold text-xs backdrop-blur-2xs">
                  <ZoomIn className="w-4 h-4" />
                  <span>Inspect Diagram</span>
                </div>
              </div>

              <div className="p-4 space-y-2 flex-1 flex flex-col justify-between">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <span
                      className="text-[10px] font-bold px-1.5 py-0.2 rounded text-white"
                      style={{ backgroundColor: diag.course_color || '#8B5A2B' }}
                    >
                      {diag.course_code}
                    </span>
                    <span className="text-[11px] text-ink-pencil truncate">
                      {diag.topic_title}
                    </span>
                  </div>

                  <h3 className="text-sm font-bold text-ink-black font-sans line-clamp-2">
                    {diag.title}
                  </h3>
                </div>

                <div className="text-[11px] text-ink-pencil font-sans line-clamp-2 pt-1 border-t border-[#F4EEE0]">
                  {diag.caption}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Lightbox Modal */}
      {activeDiagram && (
        <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-3xl w-full overflow-hidden border border-[#E2D9C8] shadow-2xl flex flex-col max-h-[90vh]">
            {/* Modal Header */}
            <div className="bg-[#FAF6EE] px-5 py-3.5 border-b border-[#E2D9C8] flex items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <span
                  className="text-[10px] font-bold px-2 py-0.5 rounded text-white"
                  style={{ backgroundColor: activeDiagram.course_color || '#8B5A2B' }}
                >
                  {activeDiagram.course_code}
                </span>
                <h3 className="text-sm font-bold text-ink-black font-sans truncate max-w-md">
                  {activeDiagram.title}
                </h3>
              </div>

              <button
                onClick={() => setActiveDiagram(null)}
                className="p-1 rounded-lg text-ink-pencil hover:text-ink-black hover:bg-[#EFE6D5] transition"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            {/* Modal Image Body */}
            <div className="bg-[#1E1E1E] p-4 flex items-center justify-center overflow-auto flex-1 min-h-[300px]">
              <img
                src={activeDiagram.file_path}
                alt={activeDiagram.title}
                className="max-h-[60vh] max-w-full object-contain rounded-md"
              />
            </div>

            {/* Modal Footer & Details */}
            <div className="p-5 bg-white space-y-3 border-t border-[#E2D9C8]">
              <div className="space-y-1">
                <div className="text-xs font-bold text-ink-black">Academic Description &amp; Clinical Context</div>
                <p className="text-xs text-ink-pencil leading-relaxed font-sans">
                  {activeDiagram.caption}
                </p>
                <div className="text-[11px] text-ink-pencil/80 pt-1">
                  Source: <b>{activeDiagram.source_reference}</b>
                </div>
              </div>

              <div className="flex items-center justify-end gap-3 pt-2 border-t border-[#F4EEE0]">
                {activeDiagram.topic_id && (
                  <button
                    onClick={() => {
                      onOpenTopic(activeDiagram.topic_id);
                      setActiveDiagram(null);
                    }}
                    className="px-4 py-2 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-xl shadow-xs transition flex items-center gap-1.5"
                  >
                    <BookOpen className="w-4 h-4" />
                    <span>Open Topic in Notebook</span>
                  </button>
                )}
                <button
                  onClick={() => setActiveDiagram(null)}
                  className="px-4 py-2 border border-[#CBD5E1] rounded-xl text-xs font-bold text-ink-black hover:bg-[#FAF6EE]"
                >
                  Close
                </button>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
