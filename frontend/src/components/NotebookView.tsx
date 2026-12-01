import React, { useState, useEffect } from 'react';
import { Lesson, Topic, VaultDocument } from '../types';
import * as api from '../api';
import { Download, Edit3, Save, ExternalLink } from 'lucide-react';

interface NotebookViewProps {
  lesson: Lesson | null;
  topic: Topic | null;
  loading: boolean;
  initialMode?: 'notebook' | 'clean' | 'revision' | 'pdf';
  onTakeQuiz: (topicId: string) => void;
  onUpdateStatus: (topicId: string, status: string) => void;
  onOpenExaminer: () => void;
  onChangeTopic?: () => void;
}

export const NotebookView: React.FC<NotebookViewProps> = ({
  lesson,
  topic,
  loading,
  initialMode = 'notebook',
  onTakeQuiz,
  onUpdateStatus,
  onOpenExaminer,
  onChangeTopic
}) => {
  const [readingMode, setReadingMode] = useState<'notebook' | 'clean' | 'revision' | 'pdf'>(initialMode);
  const [isBookmarked, setIsBookmarked] = useState(false);
  const [personalNote, setPersonalNote] = useState('');
  const [showNotesDrawer, setShowNotesDrawer] = useState(false);
  const [savingNote, setSavingNote] = useState(false);

  // PDF & Google Drive Document State
  const [topicDocs, setTopicDocs] = useState<VaultDocument[]>([]);
  const [allDocs, setAllDocs] = useState<VaultDocument[]>([]);
  const [selectedDocId, setSelectedDocId] = useState<string>('summary_pdf');
  const [embedSource, setEmbedSource] = useState<'drive' | 'local'>('drive');

  useEffect(() => {
    setReadingMode(initialMode);
  }, [initialMode, lesson?.topic_id]);

  useEffect(() => {
    if (lesson?.topic_id) {
      // 1. Load personal note
      fetch(`/api/notes/topic/${lesson.topic_id}`)
        .then(r => r.json())
        .then(data => {
          if (data && data.length > 0) {
            setPersonalNote(data[0].user_note || '');
            setIsBookmarked(Boolean(data[0].bookmark));
          } else {
            setPersonalNote('');
            setIsBookmarked(false);
          }
        })
        .catch(() => {});

      // 2. Load linked topic documents from Google Drive / vault (PDF, DOCX, PPTX)
      api.fetchTopicDocuments(lesson.topic_id).then(docs => {
        const viewable = docs.filter(d => d.is_pdf || d.is_drive_viewable || Boolean(d.google_drive_id));
        setTopicDocs(viewable);
        if (viewable.length > 0) {
          setSelectedDocId(viewable[0].id);
          setEmbedSource(viewable[0].google_drive_id ? 'drive' : 'local');
        } else {
          setSelectedDocId('summary_pdf');
        }
      }).catch(() => {});

      // 3. Load all curriculum Google Drive files for instant switching
      api.fetchAllDocuments().then(docs => {
        setAllDocs(docs.filter(d => d.is_pdf || d.is_drive_viewable || Boolean(d.google_drive_id)));
      }).catch(() => {});
    }
  }, [lesson?.topic_id]);

  const handleSaveNote = async () => {
    if (!lesson) return;
    setSavingNote(true);
    try {
      await fetch('/api/notes', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic_id: lesson.topic_id,
          user_note: personalNote,
          bookmark: isBookmarked
        })
      });
      alert('Note saved to notebook!');
    } catch (e) {
      console.error(e);
    } finally {
      setSavingNote(false);
    }
  };

  const handleDownloadPdf = () => {
    if (!lesson) return;
    window.open(`/api/lessons/topic/${lesson.topic_id}/pdf`, '_blank');
  };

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
      {/* Top Controls Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 mb-4 bg-white/80 backdrop-blur-xs p-3 rounded-lg border border-[#E2D9C8] shadow-xs">
        {/* Breadcrumb & Course */}
        <div className="flex items-center gap-2">
          <span className="px-2.5 py-1 text-xs font-bold rounded-md bg-[#8B5A2B] text-white">
            {lesson.course_code || 'COURSE'}
          </span>
          <span className="text-xs text-ink-pencil hidden sm:inline">•</span>
          <span className="text-xs text-ink-pencil font-medium hidden sm:inline truncate max-w-[200px]">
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

        {/* Reading Mode Switcher */}
        <div className="flex items-center bg-[#EFE6D5] p-1 rounded-md text-xs font-medium border border-[#E2D9C8]">
          <button
            onClick={() => setReadingMode('notebook')}
            className={`px-3 py-1 rounded-sm transition cursor-pointer ${
              readingMode === 'notebook' ? 'bg-white text-ink-black font-semibold shadow-xs' : 'text-ink-pencil hover:text-ink-black'
            }`}
          >
            Notebook
          </button>
          <button
            onClick={() => setReadingMode('clean')}
            className={`px-3 py-1 rounded-sm transition cursor-pointer ${
              readingMode === 'clean' ? 'bg-white text-ink-black font-semibold shadow-xs' : 'text-ink-pencil hover:text-ink-black'
            }`}
          >
            Clean Text
          </button>
          <button
            onClick={() => setReadingMode('pdf')}
            className={`px-3 py-1 rounded-sm transition cursor-pointer ${
              readingMode === 'pdf' ? 'bg-white text-ink-black font-semibold shadow-xs' : 'text-ink-pencil hover:text-ink-black'
            }`}
          >
            Read PDF
          </button>
          <button
            onClick={() => setReadingMode('revision')}
            className={`px-3 py-1 rounded-sm transition cursor-pointer ${
              readingMode === 'revision' ? 'bg-white text-ink-black font-semibold shadow-xs' : 'text-ink-pencil hover:text-ink-black'
            }`}
          >
            Cram Sheet
          </button>
        </div>

        {/* Status Actions */}
        <div className="flex flex-wrap items-center gap-2">
          <button
            onClick={() => setShowNotesDrawer(!showNotesDrawer)}
            className={`px-3 py-1.5 rounded-md border text-xs font-semibold transition cursor-pointer ${
              showNotesDrawer ? 'bg-amber-100 border-amber-300 text-amber-900' : 'bg-white border-[#E2D9C8] text-ink-pencil hover:text-ink-black'
            }`}
            title="My Sticky Notes"
          >
            <span>Notes</span>
          </button>

          <button
            onClick={() => {
              if (topicDocs.length > 0 || allDocs.length > 0) {
                setReadingMode('pdf');
              } else {
                handleDownloadPdf();
              }
            }}
            className="px-3 py-1.5 bg-white border border-[#E2D9C8] hover:bg-stone-50 text-ink-pen text-xs font-semibold rounded-md shadow-xs transition cursor-pointer"
            title="Read Original Google Drive PDF / Document"
          >
            <span>PDF</span>
          </button>

          <button
            onClick={onOpenExaminer}
            className="px-3 py-1.5 bg-[#FAF6EE] hover:bg-[#EFE6D5] border border-[#CBD5E1] text-ink-black text-xs font-semibold rounded-md shadow-xs transition cursor-pointer"
            title="Oral Viva Voce Practice"
          >
            <span>Oral Viva</span>
          </button>

          <button
            onClick={() => onTakeQuiz(lesson.topic_id)}
            className="px-3.5 py-1.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-md shadow-xs transition cursor-pointer"
          >
            <span>Take Quiz</span>
          </button>
        </div>
      </div>

      {/* Sticky Personal Notes Drawer */}
      {showNotesDrawer && (
        <div className="sticky-note p-4 rounded-xl border-l-4 border-amber-500 mb-6 font-sans shadow-md">
          <div className="flex items-center justify-between mb-2">
            <h4 className="font-handwriting text-2xl font-bold text-amber-950 flex items-center gap-2">
              <Edit3 className="w-4 h-4 text-amber-700" />
              My Personal Study Notes & Clinical Observations
            </h4>
            <button
              onClick={handleSaveNote}
              disabled={savingNote}
              className="px-3 py-1 bg-amber-800 hover:bg-amber-900 text-white text-xs font-bold rounded-md flex items-center gap-1 transition shadow-xs"
            >
              <Save className="w-3.5 h-3.5" />
              <span>{savingNote ? 'Saving...' : 'Save Note'}</span>
            </button>
          </div>
          <textarea
            rows={3}
            value={personalNote}
            onChange={(e) => setPersonalNote(e.target.value)}
            placeholder="Write your personal annotations, lecturer remarks, or diagnostic tips here..."
            className="w-full p-2.5 rounded-lg border border-amber-300 bg-white/90 text-xs sm:text-sm text-ink-black focus:outline-none focus:ring-2 focus:ring-amber-600 font-serif leading-relaxed"
          />
        </div>
      )}

      {/* The Physical Notebook Container OR In-App PDF Reader */}
      {readingMode === 'pdf' ? (() => {
        const activeDoc =
          selectedDocId === 'summary_pdf'
            ? null
            : topicDocs.find(d => d.id === selectedDocId) || allDocs.find(d => d.id === selectedDocId) || null;

        const iframeSrc =
          selectedDocId === 'summary_pdf' || !activeDoc
            ? `/api/lessons/topic/${lesson.topic_id}/pdf#toolbar=1&navpanes=0`
            : embedSource === 'drive' && activeDoc.google_drive_id
            ? `https://drive.google.com/file/d/${activeDoc.google_drive_id}/preview`
            : activeDoc.is_pdf
            ? `/api/documents/${selectedDocId}/pdf#toolbar=1&navpanes=0`
            : activeDoc.google_drive_id
            ? `https://drive.google.com/file/d/${activeDoc.google_drive_id}/preview`
            : `/api/documents/${selectedDocId}/pdf#toolbar=1&navpanes=0`;

        const fullscreenHref =
          selectedDocId === 'summary_pdf' || !activeDoc
            ? `/api/lessons/topic/${lesson.topic_id}/pdf`
            : activeDoc.drive_view_url && embedSource === 'drive'
            ? activeDoc.drive_view_url
            : `/api/documents/${selectedDocId}/pdf`;

        const downloadHref =
          selectedDocId === 'summary_pdf' || !activeDoc
            ? `/api/lessons/topic/${lesson.topic_id}/pdf`
            : activeDoc.drive_download_url && embedSource === 'drive'
            ? activeDoc.drive_download_url
            : `/api/documents/${selectedDocId}/pdf?download=true`;

        return (
        <div className="w-full bg-white rounded-2xl border border-[#D5CBB8] shadow-md overflow-hidden flex flex-col">
          <div className="bg-[#FAF6EE] px-4 py-3 border-b border-[#E2D9C8] flex flex-wrap items-center justify-between gap-3">
            {/* Left: Document Selector & Source Toggle */}
            <div className="flex flex-wrap items-center gap-2">
              <select
                value={selectedDocId}
                onChange={e => {
                  const val = e.target.value;
                  setSelectedDocId(val);
                  if (val !== 'summary_pdf') {
                    const doc = topicDocs.find(d => d.id === val) || allDocs.find(d => d.id === val);
                    if (doc?.google_drive_id) setEmbedSource('drive');
                  }
                }}
                className="bg-white border border-[#CBD5E1] rounded-lg px-2.5 py-1.5 text-xs font-semibold text-ink-black max-w-xs sm:max-w-md focus:outline-none focus:ring-1 focus:ring-[#8B5A2B] cursor-pointer"
              >
                {topicDocs.length > 0 && (
                  <optgroup label="This Topic's Google Drive Files">
                    {topicDocs.map(d => (
                      <option key={d.id} value={d.id}>
                        Drive {d.file_extension.replace('.', '').toUpperCase()}: {d.file_name}
                      </option>
                    ))}
                  </optgroup>
                )}
                {allDocs.length > 0 && (
                  <optgroup label="All RADIOGRAPHY Drive Files & Textbooks">
                    {allDocs.filter(d => !topicDocs.some(td => td.id === d.id)).map(d => (
                      <option key={d.id} value={d.id}>
                        [{d.course_code || 'REF'}] {d.file_name}
                      </option>
                    ))}
                  </optgroup>
                )}
                <option value="summary_pdf">
                  Curated Revision Guide: {lesson.title} (Summary PDF)
                </option>
              </select>

              {/* Source Switcher: Google Drive Cloud Embed vs Local Vault */}
              {activeDoc && activeDoc.is_pdf && (
                <div className="inline-flex bg-[#EFE6D5] p-0.5 rounded-lg border border-[#E2D9C8] text-[11px]">
                  <button
                    onClick={() => setEmbedSource('drive')}
                    className={`px-2 py-1 rounded-md transition cursor-pointer ${
                      embedSource === 'drive'
                        ? 'bg-white text-ink-black font-bold shadow-xs'
                        : 'text-ink-pencil hover:text-ink-black'
                    }`}
                    title="View live via Google Drive cloud reader"
                  >
                    Google Drive
                  </button>
                  <button
                    onClick={() => setEmbedSource('local')}
                    className={`px-2 py-1 rounded-md transition cursor-pointer ${
                      embedSource === 'local'
                        ? 'bg-white text-ink-black font-bold shadow-xs'
                        : 'text-ink-pencil hover:text-ink-black'
                    }`}
                    title="Stream local offline PDF copy from vault"
                  >
                    Local Vault
                  </button>
                </div>
              )}
            </div>

            {/* Right: Actions */}
            <div className="flex flex-wrap items-center gap-2">
              <a
                href="https://drive.google.com/drive/folders/1dJwhwoUVx5u75VPvxUPsRxoAdp3Yaw59"
                target="_blank"
                rel="noopener noreferrer"
                className="px-2.5 py-1.5 bg-white hover:bg-[#FAF6EE] border border-[#CBD5E1] rounded-lg text-xs font-semibold text-ink-pencil hover:text-ink-black flex items-center gap-1 transition"
                title="Open RADIOGRAPHY Folder on Google Drive"
              >
                <ExternalLink className="w-3.5 h-3.5 text-[#8B5A2B]" />
                <span>Drive Folder</span>
              </a>
              <a
                href={fullscreenHref}
                target="_blank"
                rel="noopener noreferrer"
                className="px-2.5 py-1.5 bg-white hover:bg-[#FAF6EE] border border-[#CBD5E1] rounded-lg text-xs font-semibold text-ink-pencil hover:text-ink-black flex items-center gap-1 transition"
              >
                <span>Open Tab</span>
              </a>
              <a
                href={downloadHref}
                target="_blank"
                rel="noopener noreferrer"
                download
                className="px-3 py-1.5 bg-[#8B5A2B] hover:bg-[#704214] text-white rounded-lg text-xs font-bold flex items-center gap-1.5 transition shadow-xs cursor-pointer"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Download</span>
              </a>
            </div>
          </div>

          {/* Embedded PDF / Drive Document Viewer Iframe */}
          <div className="w-full h-[82vh] bg-stone-100">
            <iframe
              key={`${selectedDocId}_${embedSource}`}
              src={iframeSrc}
              className="w-full h-full border-none"
              title="Google Drive Document Viewer"
              allow="autoplay"
            />
          </div>
        </div>
        );
      })() : (
        <div className={`relative flex rounded-xl overflow-hidden border border-[#D5CBB8] shadow-notebook ${
          readingMode === 'clean' ? 'bg-white' : 'notebook-page'
        }`}>
        {/* Realistic Spiral Spine on Left (Visible in Notebook Mode) */}
        {readingMode === 'notebook' && (
          <div className="hidden sm:block spiral-spine border-r border-[#CBD5E1] shrink-0" />
        )}

        {/* Page Content */}
        <div className="flex-1 p-6 sm:p-12 sm:pl-16 min-h-[800px] text-ink-pen font-serif">
          {/* Header Title (Handwritten Style) */}
          <div className="border-b-2 border-ink-pen/20 pb-4 mb-6">
            <div className="flex items-center justify-between">
              <span className="font-sans text-[11px] uppercase tracking-wider text-ink-pencil font-semibold">
                Lesson Notebook • Page 1
              </span>
              {lesson.is_cached && (
                <span className="text-[10px] font-sans px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-200">
                  ✓ Cached Locally (Offline Available)
                </span>
              )}
            </div>
            <h1 className="font-handwriting text-3xl sm:text-5xl font-bold text-ink-black mt-2 leading-tight">
              {lesson.title}
            </h1>
          </div>

          {/* REVISION MODE VIEW */}
          {readingMode === 'revision' ? (
            <div className="space-y-6 font-sans">
              <div className="bg-[#FEF08A]/40 p-5 rounded-lg border border-amber-200">
                <h3 className="font-handwriting text-2xl font-bold text-amber-950 mb-2">
                  Quick Exam Revision Sheet
                </h3>
                <p className="text-sm text-amber-900 leading-relaxed font-serif">
                  {lesson.quick_revision_summary}
                </p>
              </div>

              {/* High-Yield Exam Points */}
              <div className="bg-white p-5 rounded-lg border border-[#E2D9C8] shadow-xs">
                <h3 className="font-handwriting text-2xl font-bold text-ink-red mb-3">
                  ⚠️ Must-Know University Exam Points
                </h3>
                <ul className="space-y-2">
                  {lesson.exam_focus_points.map((pt, i) => (
                    <li key={i} className="flex items-start gap-2.5 text-sm text-ink-black">
                      <span className="w-5 h-5 rounded-full bg-red-100 text-red-700 flex items-center justify-center font-bold text-xs shrink-0 mt-0.5">
                        {i + 1}
                      </span>
                      <span>{pt}</span>
                    </li>
                  ))}
                </ul>
              </div>

              {/* Ready for test prompt */}
              <div className="text-center pt-4">
                <button
                  onClick={() => onTakeQuiz(lesson.topic_id)}
                  className="px-6 py-3 bg-[#8B5A2B] hover:bg-[#704214] text-white font-bold rounded-lg shadow-md transition inline-flex items-center cursor-pointer"
                >
                  Test Your Recall: Take Topic Quiz
                </button>
              </div>
            </div>
          ) : (
            /* NOTEBOOK & CLEAN READING VIEW */
            <div className="space-y-8">
              {/* Introduction & Clinical Significance */}
              <div className="bg-[#FFFDF9]/80 p-5 rounded-lg border border-[#E2D9C8]/80 shadow-xs">
                <h3 className="font-handwriting text-2xl font-bold text-ink-black mb-1.5">
                  1. Clinical Overview & Significance
                </h3>
                <p className="text-base text-ink-pen leading-relaxed font-serif">
                  {lesson.introduction}
                </p>
              </div>

              {/* Learning Objectives */}
              {lesson.learning_objectives && lesson.learning_objectives.length > 0 && (
                <div className="sticky-note p-4 rounded-md">
                  <h4 className="font-handwriting text-xl font-bold text-amber-950 mb-2">
                    🎯 Examination Learning Objectives:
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
                    2. Foundational Concepts & Terminology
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
                    4. Comparative Analysis & Diagnostic Tables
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

              {/* Examination Focus Highlights */}
              <div className="bg-[#FEF08A]/30 p-5 rounded-lg border border-amber-300">
                <h3 className="font-handwriting text-2xl font-bold text-red-800 mb-2">
                  5. High-Yield Examination Points & Pitfalls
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

              {/* Source Attribution & Lecturer Grounding */}
              <div className="pt-4 border-t border-[#E2D9C8] text-xs font-sans text-ink-pencil flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <span className="font-semibold text-ink-black">Primary Sources Cited: </span>
                  {lesson.source_references.join(' • ')}
                </div>
                <div>Curriculum: Medical Radiography</div>
              </div>

              {/* Study Completion & Quiz Action */}
              <div className="bg-[#FAF6EE] p-5 rounded-xl border border-[#E2D9C8] flex flex-col sm:flex-row items-center justify-between gap-4 mt-8">
                <div>
                  <h4 className="font-handwriting text-2xl font-bold text-ink-black">Finished Reading This Topic?</h4>
                  <p className="text-xs text-ink-pencil font-sans">
                    Test your memory immediately with 5 examination questions.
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
                    onClick={() => onTakeQuiz(lesson.topic_id)}
                    className="flex-1 sm:flex-none px-5 py-2.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-lg shadow-md transition flex items-center justify-center cursor-pointer"
                  >
                    <span>Take Quiz</span>
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
      )}
    </div>
  );
};
