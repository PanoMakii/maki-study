import React, { useState, useEffect } from 'react';
import { Send, X, RotateCcw, CheckCircle, Key } from 'lucide-react';

interface ExaminerModalProps {
  topicId: string;
  topicTitle: string;
  courseCode: string;
  isOpen: boolean;
  onClose: () => void;
}

export const ExaminerModal: React.FC<ExaminerModalProps> = ({
  topicId,
  topicTitle,
  courseCode,
  isOpen,
  onClose
}) => {
  const [dialogue, setDialogue] = useState<Array<{ role: string; text: string }>>([]);
  const [currentTurn, setCurrentTurn] = useState<number>(1);
  const [studentInput, setStudentInput] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [isConcluded, setIsConcluded] = useState<boolean>(false);
  const [aiPowered, setAiPowered] = useState<boolean>(false);
  const [showKeyInput, setShowKeyInput] = useState<boolean>(false);
  const [geminiKey, setGeminiKey] = useState<string>(() => localStorage.getItem('maki_gemini_key') || '');

  useEffect(() => {
    if (isOpen && topicId) {
      startViva();
    }
  }, [isOpen, topicId]);

  const buildHeaders = () => {
    const h: Record<string, string> = { 'Content-Type': 'application/json' };
    if (geminiKey.trim()) {
      h['X-Gemini-Key'] = geminiKey.trim();
    }
    return h;
  };

  const startViva = async () => {
    setLoading(true);
    setDialogue([]);
    setIsConcluded(false);
    setCurrentTurn(1);
    try {
      const res = await fetch('/api/examiner/start', {
        method: 'POST',
        headers: buildHeaders(),
        body: JSON.stringify({ topic_id: topicId })
      });
      const data = await res.json();
      setDialogue(data.dialogue_history || [{ role: 'examiner', text: data.examiner_message }]);
      setCurrentTurn(data.turn || 1);
      setIsConcluded(data.is_concluded || false);
      setAiPowered(Boolean(data.ai_powered));
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSaveKey = () => {
    localStorage.setItem('maki_gemini_key', geminiKey.trim());
    setShowKeyInput(false);
    startViva();
  };

  const handleSendResponse = async () => {
    if (!studentInput.trim() || loading || isConcluded) return;

    const answer = studentInput.trim();
    setStudentInput('');
    const currentHistory = [...dialogue];
    setDialogue(prev => [...prev, { role: 'student', text: answer }]);
    setLoading(true);

    try {
      const res = await fetch('/api/examiner/turn', {
        method: 'POST',
        headers: buildHeaders(),
        body: JSON.stringify({
          topic_id: topicId,
          student_answer: answer,
          dialogue_history: currentHistory
        })
      });
      const data = await res.json();
      setDialogue(data.dialogue_history || [
        ...currentHistory,
        { role: 'student', text: answer },
        { role: 'examiner', text: data.examiner_message }
      ]);
      setCurrentTurn(data.turn || currentTurn + 1);
      setIsConcluded(data.is_concluded || false);
      setAiPowered(Boolean(data.ai_powered));
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 bg-black/60 backdrop-blur-xs flex items-center justify-center p-4">
      <div className="bg-[#FAF6EE] rounded-2xl border border-[#D5CBB8] shadow-2xl max-w-2xl w-full flex flex-col h-[650px] overflow-hidden">
        {/* Header */}
        <div className="bg-[#EFE6D5] px-6 py-4 border-b border-[#E2D9C8] flex items-center justify-between gap-2">
          <div className="min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="font-handwriting text-2xl font-bold text-ink-black">
                Oral Viva Voce
              </h3>
              <span className="text-[10px] px-2 py-0.5 rounded font-bold bg-[#8B5A2B] text-white">
                {courseCode}
              </span>
              <span className={`text-[10px] px-2 py-0.5 rounded font-bold border ${
                aiPowered
                  ? 'bg-emerald-50 text-emerald-800 border-emerald-300'
                  : 'bg-amber-50 text-amber-800 border-amber-300'
              }`}>
                {aiPowered ? 'Gemini AI Active' : 'Syllabus Fallback'}
              </span>
            </div>
            <p className="text-xs text-ink-pencil font-sans truncate max-w-md mt-0.5">
              Topic: {topicTitle} • Turn {currentTurn} of 4
            </p>
          </div>

          <div className="flex items-center gap-1.5 shrink-0">
            <button
              onClick={() => setShowKeyInput(!showKeyInput)}
              className="px-2.5 py-1.5 rounded-lg bg-white hover:bg-[#FAF6EE] border border-[#CBD5E1] text-[11px] font-semibold text-ink-black flex items-center gap-1 cursor-pointer"
              title="Configure personal Gemini API Key for AI Oral Viva"
            >
              <Key className="w-3.5 h-3.5 text-[#8B5A2B]" />
              <span>AI Key</span>
            </button>
            <button
              onClick={onClose}
              className="p-1.5 rounded-full hover:bg-black/10 text-ink-pencil transition cursor-pointer"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Optional Gemini API Key Bar */}
        {showKeyInput && (
          <div className="px-6 py-3 bg-white border-b border-[#E2D9C8] flex flex-col sm:flex-row items-stretch sm:items-center gap-2 text-xs font-sans">
            <input
              type="password"
              value={geminiKey}
              onChange={(e) => setGeminiKey(e.target.value)}
              placeholder="Paste free Google Gemini API key (aistudio.google.com)..."
              className="flex-1 px-3 py-1.5 rounded-lg border border-[#CBD5E1] bg-[#FAF6EE] text-ink-black focus:outline-none focus:ring-1 focus:ring-[#8B5A2B]"
            />
            <button
              onClick={handleSaveKey}
              className="px-3.5 py-1.5 bg-[#8B5A2B] hover:bg-[#704214] text-white font-bold rounded-lg cursor-pointer"
            >
              Save &amp; Restart Viva
            </button>
          </div>
        )}

        {/* Dialogue Scrollable Area */}
        <div className="flex-1 p-6 overflow-y-auto space-y-4 notebook-page">
          {dialogue.map((msg, idx) => {
            const isExaminer = msg.role === 'examiner';
            return (
              <div
                key={idx}
                className={`flex flex-col ${isExaminer ? 'items-start' : 'items-end'}`}
              >
                <div className="text-[10px] uppercase font-sans font-bold text-ink-pencil mb-1 px-1">
                  {isExaminer ? 'Examiner' : 'Candidate (You)'}
                </div>
                <div
                  className={`p-4 rounded-xl text-xs sm:text-sm max-w-[85%] shadow-xs leading-relaxed whitespace-pre-wrap ${
                    isExaminer
                      ? 'bg-white border border-[#E2D9C8] text-ink-black font-serif'
                      : 'bg-[#8B5A2B] text-white font-sans font-medium'
                  }`}
                >
                  {msg.text}
                </div>
              </div>
            );
          })}

          {loading && (
            <div className="flex items-center gap-2 text-xs text-ink-pencil font-sans py-2">
              <div className="w-3 h-3 rounded-full bg-[#8B5A2B] animate-ping" />
              <span>AI Examiner is evaluating your response...</span>
            </div>
          )}

          {isConcluded && (
            <div className="p-4 bg-emerald-50 rounded-xl border border-emerald-300 text-center space-y-2 mt-4">
              <CheckCircle className="w-6 h-6 text-emerald-700 mx-auto" />
              <h4 className="font-handwriting text-xl font-bold text-emerald-950">
                Viva Voce Concluded
              </h4>
              <p className="text-xs text-emerald-800 font-sans">
                Review the examiner's feedback and appraisal above.
              </p>
            </div>
          )}
        </div>

        {/* Input Bar */}
        <div className="bg-[#EFE6D5]/80 p-4 border-t border-[#E2D9C8]">
          {!isConcluded ? (
            <div className="flex items-center gap-2">
              <input
                type="text"
                disabled={loading}
                value={studentInput}
                onChange={(e) => setStudentInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSendResponse()}
                placeholder="Type your spoken answer to the professor..."
                className="flex-1 p-3 text-xs sm:text-sm rounded-xl border border-[#D5CBB8] bg-white focus:outline-none focus:ring-2 focus:ring-[#8B5A2B] font-sans"
              />
              <button
                disabled={loading || !studentInput.trim()}
                onClick={handleSendResponse}
                className="p-3 bg-[#8B5A2B] hover:bg-[#704214] disabled:opacity-50 text-white rounded-xl shadow-xs transition cursor-pointer"
              >
                <Send className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <div className="flex items-center justify-between">
              <button
                onClick={startViva}
                className="px-4 py-2 bg-white border border-[#E2D9C8] hover:bg-stone-50 text-xs font-bold rounded-lg transition flex items-center gap-1.5 cursor-pointer"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Restart Viva</span>
              </button>
              <button
                onClick={onClose}
                className="px-5 py-2 bg-[#8B5A2B] text-white text-xs font-bold rounded-lg shadow-xs transition cursor-pointer"
              >
                Done
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
