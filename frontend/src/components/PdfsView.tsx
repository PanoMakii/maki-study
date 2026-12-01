import React, { useEffect, useRef, useState } from 'react';
import { Course, VaultDocument } from '../types';
import * as api from '../api';
import { Download, ExternalLink, Volume2, Square, Play, Pause, SkipBack, SkipForward } from 'lucide-react';

interface PdfsViewProps {
  courses: Course[];
  initialDocId?: string | null;
}

const FEMALE_VOICE_PATTERNS = [
  'aria', 'jenny', 'zira', 'hazel', 'susan', 'libby', 'sonia', 'maisie',
  'google uk english female', 'google us english', 'samantha', 'victoria',
  'karen', 'moira', 'tessa', 'fiona', 'serena', 'kate', 'allison', 'ava',
  'female', 'woman', 'girl'
];

function pickPreferredFemaleVoice(voices: SpeechSynthesisVoice[]): SpeechSynthesisVoice | null {
  if (!voices || voices.length === 0) return null;
  const englishVoices = voices.filter(v => v.lang.toLowerCase().startsWith('en'));
  const pool = englishVoices.length > 0 ? englishVoices : voices;

  for (const pattern of FEMALE_VOICE_PATTERNS) {
    const match = pool.find(v => v.name.toLowerCase().includes(pattern));
    if (match) return match;
  }
  return pool[0];
}

export const PdfsView: React.FC<PdfsViewProps> = ({ courses, initialDocId }) => {
  const [docs, setDocs] = useState<VaultDocument[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCourse, setSelectedCourse] = useState<string>('all');
  const [typeFilter, setTypeFilter] = useState<'all' | 'pdf' | 'pptx' | 'docx'>('all');
  const [activeDoc, setActiveDoc] = useState<VaultDocument | null>(null);
  const [embedSource, setEmbedSource] = useState<'drive' | 'local'>('drive');

  // Text-to-Speech (Female Voice) state
  const [chunks, setChunks] = useState<{ label: string; text: string }[]>([]);
  const [ttsLoading, setTtsLoading] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [isPaused, setIsPaused] = useState(false);
  const [chunkIdx, setChunkIdx] = useState(0);
  const [speechRate, setSpeechRate] = useState(1.0);
  const [voices, setVoices] = useState<SpeechSynthesisVoice[]>([]);
  const [selectedVoiceName, setSelectedVoiceName] = useState<string>('');
  const speakingRef = useRef(false);
  const chunksRef = useRef<{ label: string; text: string }[]>([]);
  const rateRef = useRef(1.0);
  const voiceNameRef = useRef('');

  useEffect(() => {
    chunksRef.current = chunks;
  }, [chunks]);

  useEffect(() => {
    rateRef.current = speechRate;
  }, [speechRate]);

  useEffect(() => {
    voiceNameRef.current = selectedVoiceName;
  }, [selectedVoiceName]);

  // Load documents (PDFs, Slides, DOCX)
  useEffect(() => {
    setLoading(true);
    api.fetchAllDocuments()
      .then(all => {
        const supported = all.filter(d =>
          ['.pdf', '.pptx', '.ppt', '.docx', '.doc'].includes((d.file_extension || '').toLowerCase())
        );
        setDocs(supported);
        if (supported.length > 0) {
          const initial = initialDocId ? supported.find(d => d.id === initialDocId) : null;
          setActiveDoc(initial || supported[0]);
        }
      })
      .finally(() => setLoading(false));
  }, [initialDocId]);

  // Discover available female voices
  useEffect(() => {
    if (!('speechSynthesis' in window)) return;
    const loadVoices = () => {
      const available = window.speechSynthesis.getVoices();
      if (available.length > 0) {
        setVoices(available);
        if (!voiceNameRef.current) {
          const female = pickPreferredFemaleVoice(available);
          if (female) setSelectedVoiceName(female.name);
        }
      }
    };
    loadVoices();
    window.speechSynthesis.onvoiceschanged = loadVoices;
    return () => {
      stopSpeech();
    };
  }, []);

  // Load extractable text chunks whenever activeDoc changes
  useEffect(() => {
    stopSpeech();
    if (!activeDoc) return;
    setEmbedSource(activeDoc.google_drive_id ? 'drive' : 'local');
    setTtsLoading(true);
    api.fetchDocumentText(activeDoc.id)
      .then(res => {
        setChunks(res.chunks || []);
        setChunkIdx(0);
      })
      .catch(() => setChunks([]))
      .finally(() => setTtsLoading(false));
  }, [activeDoc?.id]);

  const stopSpeech = () => {
    speakingRef.current = false;
    setIsSpeaking(false);
    setIsPaused(false);
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
  };

  const speakChunkAt = (index: number) => {
    if (!('speechSynthesis' in window)) {
      alert('Text-to-speech is not supported in this browser.');
      return;
    }
    const list = chunksRef.current;
    if (!list || index >= list.length || index < 0) {
      stopSpeech();
      return;
    }

    window.speechSynthesis.cancel();
    const item = list[index];
    const utterance = new SpeechSynthesisUtterance(`${item.label}. ${item.text}`);
    const available = window.speechSynthesis.getVoices();
    const chosenVoice =
      available.find(v => v.name === voiceNameRef.current) ||
      pickPreferredFemaleVoice(available);

    if (chosenVoice) {
      utterance.voice = chosenVoice;
      const isExplicitMale = /david|mark|george|daniel|james|male/i.test(chosenVoice.name);
      utterance.pitch = isExplicitMale ? 1.35 : 1.08;
    } else {
      utterance.pitch = 1.15;
    }
    utterance.rate = rateRef.current;

    utterance.onend = () => {
      if (speakingRef.current && index + 1 < chunksRef.current.length) {
        setChunkIdx(index + 1);
        speakChunkAt(index + 1);
      } else {
        speakingRef.current = false;
        setIsSpeaking(false);
        setIsPaused(false);
      }
    };
    utterance.onerror = () => {
      speakingRef.current = false;
      setIsSpeaking(false);
      setIsPaused(false);
    };

    speakingRef.current = true;
    setIsSpeaking(true);
    setIsPaused(false);
    setChunkIdx(index);
    window.speechSynthesis.speak(utterance);
  };

  const handlePlayPause = () => {
    if (!('speechSynthesis' in window)) return;
    if (!isSpeaking) {
      speakChunkAt(chunkIdx);
    } else if (isPaused) {
      window.speechSynthesis.resume();
      setIsPaused(false);
    } else {
      window.speechSynthesis.pause();
      setIsPaused(true);
    }
  };

  const filteredDocs = docs.filter(d => {
    const ext = (d.file_extension || '').toLowerCase();
    const courseMatch = selectedCourse === 'all' || d.course_id === selectedCourse;
    const typeMatch =
      typeFilter === 'all' ||
      (typeFilter === 'pdf' && ext === '.pdf') ||
      (typeFilter === 'pptx' && (ext === '.pptx' || ext === '.ppt')) ||
      (typeFilter === 'docx' && (ext === '.docx' || ext === '.doc'));
    return courseMatch && typeMatch;
  });

  const iframeSrc = activeDoc
    ? embedSource === 'drive' && activeDoc.google_drive_id
      ? `https://drive.google.com/file/d/${activeDoc.google_drive_id}/preview`
      : activeDoc.is_pdf
      ? `/api/documents/${activeDoc.id}/pdf#toolbar=1&navpanes=0`
      : activeDoc.google_drive_id
      ? `https://drive.google.com/file/d/${activeDoc.google_drive_id}/preview`
      : `/api/documents/${activeDoc.id}/pdf`
    : '';

  return (
    <div className="max-w-7xl mx-auto py-6 px-4 space-y-5">
      {/* Top Bar: Title & Filters */}
      <div className="bg-[#FAF6EE] p-5 rounded-xl border border-[#E2D9C8] flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <h2 className="font-handwriting text-3xl font-bold text-ink-black">
            PDFs, Lecture Slides &amp; Word Notes
          </h2>
          <p className="text-xs text-ink-pencil font-sans">
            Read original course PDFs, PPTX slides, and DOCX materials with built-in female-voice Read Aloud.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <select
            value={selectedCourse}
            onChange={e => setSelectedCourse(e.target.value)}
            className="bg-white border border-[#CBD5E1] rounded-lg px-3 py-1.5 text-xs font-semibold text-ink-black"
          >
            <option value="all">All Courses ({docs.length} files)</option>
            {courses.filter(c => c.id !== 'course_all').map(c => (
              <option key={c.id} value={c.id}>{c.code} — {c.title}</option>
            ))}
          </select>

          <div className="inline-flex bg-[#EFE6D5] p-0.5 rounded-lg border border-[#E2D9C8] text-xs font-sans">
            {([
              { id: 'all', label: 'All' },
              { id: 'pdf', label: 'PDFs' },
              { id: 'pptx', label: 'Slides' },
              { id: 'docx', label: 'DOCX' }
            ] as const).map(f => (
              <button
                key={f.id}
                onClick={() => setTypeFilter(f.id)}
                className={`px-2.5 py-1 rounded-md transition cursor-pointer ${
                  typeFilter === f.id
                    ? 'bg-white text-ink-black font-bold shadow-xs'
                    : 'text-ink-pencil hover:text-ink-black'
                }`}
              >
                {f.label}
              </button>
            ))}
          </div>

          <a
            href="https://drive.google.com/drive/folders/1dJwhwoUVx5u75VPvxUPsRxoAdp3Yaw59"
            target="_blank"
            rel="noopener noreferrer"
            className="px-3 py-1.5 bg-white hover:bg-[#EFE6D5] border border-[#CBD5E1] rounded-lg text-xs font-semibold text-ink-black flex items-center gap-1 transition"
          >
            <ExternalLink className="w-3.5 h-3.5 text-[#8B5A2B]" />
            <span>Drive Folder</span>
          </a>
        </div>
      </div>

      {/* Main Split View: File List (left) & Reader + Speech Controls (right) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        {/* Document List */}
        <div className="lg:col-span-4 bg-white rounded-xl border border-[#E2D9C8] overflow-hidden flex flex-col max-h-[82vh]">
          <div className="px-4 py-3 bg-[#FAF6EE] border-b border-[#E2D9C8] text-xs font-bold text-ink-black font-sans flex justify-between">
            <span>Course Materials ({filteredDocs.length})</span>
            <span className="text-ink-pencil font-normal">Click to open</span>
          </div>

          <div className="flex-1 overflow-y-auto divide-y divide-[#F4EEE0]">
            {loading ? (
              <div className="p-8 text-center text-xs text-ink-pencil">Loading documents...</div>
            ) : filteredDocs.length === 0 ? (
              <div className="p-8 text-center text-xs text-ink-pencil">No matching files for this filter.</div>
            ) : (
              filteredDocs.map(doc => {
                const isSelected = activeDoc?.id === doc.id;
                const extLabel = (doc.file_extension || '').replace('.', '').toUpperCase();
                const mb = doc.file_size ? (doc.file_size / (1024 * 1024)).toFixed(1) : '0.0';
                return (
                  <button
                    key={doc.id}
                    onClick={() => setActiveDoc(doc)}
                    className={`w-full text-left px-4 py-3 transition cursor-pointer flex items-start justify-between gap-2 ${
                      isSelected ? 'bg-[#EFE6D5]/70 border-l-4 border-[#8B5A2B]' : 'hover:bg-[#FAF6EE]'
                    }`}
                  >
                    <div className="min-w-0">
                      <div className="flex items-center gap-1.5 mb-1">
                        <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-[#8B5A2B] text-white">
                          {doc.course_code || 'REF'}
                        </span>
                        <span className="text-[10px] font-bold px-1.5 py-0.5 rounded bg-[#FAF6EE] border border-[#E2D9C8] text-ink-pencil">
                          {extLabel}
                        </span>
                        <span className="text-[10px] text-ink-pencil">{mb} MB</span>
                      </div>
                      <div className="text-xs font-semibold text-ink-black line-clamp-2 font-sans">
                        {doc.file_name}
                      </div>
                    </div>
                  </button>
                );
              })
            )}
          </div>
        </div>

        {/* Viewer + Female-Voice Read Aloud Panel */}
        <div className="lg:col-span-8 space-y-4">
          {activeDoc ? (
            <>
              {/* Text-to-Speech (Girl Voice) Bar */}
              <div className="bg-[#FAF6EE] p-4 rounded-xl border border-[#E2D9C8] space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center gap-2">
                    <Volume2 className="w-4 h-4 text-[#8B5A2B]" />
                    <span className="text-xs font-bold text-ink-black font-sans">
                      Read Aloud (Female Voice)
                    </span>
                    <span className="text-[11px] text-ink-pencil font-sans">
                      {ttsLoading
                        ? 'Preparing text...'
                        : chunks.length > 0
                        ? `Section ${chunkIdx + 1} of ${chunks.length}: ${chunks[chunkIdx]?.label || ''}`
                        : 'No text chunks'}
                    </span>
                  </div>

                  <div className="flex flex-wrap items-center gap-1.5">
                    <button
                      onClick={() => speakChunkAt(Math.max(0, chunkIdx - 1))}
                      disabled={ttsLoading || chunkIdx === 0}
                      className="p-1.5 bg-white border border-[#CBD5E1] rounded-lg text-ink-black hover:bg-[#EFE6D5] disabled:opacity-40 cursor-pointer"
                      title="Previous section"
                    >
                      <SkipBack className="w-3.5 h-3.5" />
                    </button>

                    <button
                      onClick={handlePlayPause}
                      disabled={ttsLoading || chunks.length === 0}
                      className="px-3 py-1.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-lg flex items-center gap-1.5 disabled:opacity-40 cursor-pointer"
                    >
                      {isSpeaking && !isPaused ? (
                        <>
                          <Pause className="w-3.5 h-3.5" />
                          <span>Pause</span>
                        </>
                      ) : (
                        <>
                          <Play className="w-3.5 h-3.5" />
                          <span>{isPaused ? 'Resume' : 'Listen'}</span>
                        </>
                      )}
                    </button>

                    <button
                      onClick={stopSpeech}
                      disabled={!isSpeaking && !isPaused}
                      className="p-1.5 bg-white border border-[#CBD5E1] rounded-lg text-ink-red hover:bg-rose-50 disabled:opacity-40 cursor-pointer"
                      title="Stop reading"
                    >
                      <Square className="w-3.5 h-3.5" />
                    </button>

                    <button
                      onClick={() => speakChunkAt(Math.min(chunks.length - 1, chunkIdx + 1))}
                      disabled={ttsLoading || chunkIdx >= chunks.length - 1}
                      className="p-1.5 bg-white border border-[#CBD5E1] rounded-lg text-ink-black hover:bg-[#EFE6D5] disabled:opacity-40 cursor-pointer"
                      title="Next section"
                    >
                      <SkipForward className="w-3.5 h-3.5" />
                    </button>

                    <select
                      value={speechRate}
                      onChange={e => setSpeechRate(Number(e.target.value))}
                      className="bg-white border border-[#CBD5E1] rounded-lg px-2 py-1 text-[11px] font-semibold text-ink-black"
                      title="Reading speed"
                    >
                      <option value={0.9}>0.9x</option>
                      <option value={1.0}>1.0x</option>
                      <option value={1.15}>1.15x</option>
                      <option value={1.3}>1.3x</option>
                    </select>

                    {voices.length > 0 && (
                      <select
                        value={selectedVoiceName}
                        onChange={e => setSelectedVoiceName(e.target.value)}
                        className="bg-white border border-[#CBD5E1] rounded-lg px-2 py-1 text-[11px] font-medium text-ink-black max-w-[160px]"
                        title="Voice selection (Female default)"
                      >
                        {voices.filter(v => v.lang.toLowerCase().startsWith('en')).map(v => (
                          <option key={v.name} value={v.name}>{v.name}</option>
                        ))}
                      </select>
                    )}
                  </div>
                </div>

                {chunks[chunkIdx] && (
                  <div className="p-2.5 bg-white rounded-lg border border-[#E2D9C8] text-xs font-serif text-ink-pen line-clamp-2">
                    {chunks[chunkIdx].text}
                  </div>
                )}
              </div>

              {/* Document Preview Container */}
              <div className="bg-white rounded-xl border border-[#D5CBB8] overflow-hidden shadow-xs">
                <div className="px-4 py-2.5 bg-[#FAF6EE] border-b border-[#E2D9C8] flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="text-xs font-bold text-ink-black truncate max-w-xs sm:max-w-md font-sans">
                      {activeDoc.file_name}
                    </span>
                    {activeDoc.is_pdf && activeDoc.google_drive_id && (
                      <div className="inline-flex bg-[#EFE6D5] p-0.5 rounded-lg border border-[#E2D9C8] text-[11px]">
                        <button
                          onClick={() => setEmbedSource('drive')}
                          className={`px-2 py-0.5 rounded-md cursor-pointer ${
                            embedSource === 'drive' ? 'bg-white text-ink-black font-bold' : 'text-ink-pencil'
                          }`}
                        >
                          Google Drive
                        </button>
                        <button
                          onClick={() => setEmbedSource('local')}
                          className={`px-2 py-0.5 rounded-md cursor-pointer ${
                            embedSource === 'local' ? 'bg-white text-ink-black font-bold' : 'text-ink-pencil'
                          }`}
                        >
                          Local Vault
                        </button>
                      </div>
                    )}
                  </div>

                  <div className="flex items-center gap-2">
                    {activeDoc.drive_view_url && (
                      <a
                        href={activeDoc.drive_view_url}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="px-2.5 py-1 bg-white border border-[#CBD5E1] rounded-lg text-xs font-semibold text-ink-black hover:bg-[#FAF6EE] flex items-center gap-1"
                      >
                        <ExternalLink className="w-3 h-3 text-[#8B5A2B]" />
                        <span>Open Tab</span>
                      </a>
                    )}
                    <a
                      href={activeDoc.drive_download_url || `/api/documents/${activeDoc.id}/pdf?download=true`}
                      target="_blank"
                      rel="noopener noreferrer"
                      download
                      className="px-3 py-1 bg-[#8B5A2B] hover:bg-[#704214] text-white rounded-lg text-xs font-bold flex items-center gap-1"
                    >
                      <Download className="w-3 h-3" />
                      <span>Download</span>
                    </a>
                  </div>
                </div>

                <div className="w-full h-[72vh] bg-stone-100">
                  <iframe
                    key={`${activeDoc.id}_${embedSource}`}
                    src={iframeSrc}
                    className="w-full h-full border-none"
                    title={activeDoc.file_name}
                    allow="autoplay"
                  />
                </div>
              </div>
            </>
          ) : (
            <div className="p-12 bg-white rounded-xl border border-[#E2D9C8] text-center text-xs text-ink-pencil">
              Select any PDF, slide deck, or Word document from the left list to read or listen aloud.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
