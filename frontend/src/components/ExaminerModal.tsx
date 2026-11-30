import React, { useState, useEffect } from 'react';
import { BrainCircuit, Send, X, RotateCcw, Award, CheckCircle } from 'lucide-react';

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

  useEffect(() => {
    if (isOpen && topicId) {
      startViva();
    }
  }, [isOpen, topicId]);

  const startViva = async () => {
    setLoading(true);
    setDialogue([]);
    setIsConcluded(false);
    setCurrentTurn(1);
    try {
      const res = await fetch('/api/examiner/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ topic_id: topicId })
      });
      const data = await res.json();
      setDialogue(data.dialogue_history || [{ role: 'examiner', text: data.examiner_message }]);
      setCurrentTurn(data.turn || 1);
      setIsConcluded(data.is_concluded || false);
    } catch (e) {
      console.error(e);
    } finally {
      setLoading(false);
    }
  };

  const handleSendResponse = async () => {
    if (!studentInput.trim() || loading || isConcluded) return;

    const answer = studentInput.trim();
    setStudentInput('');
    setDialogue(prev => [...prev, { role: 'student', text: answer }]);
    setLoading(true);

    try {
      const res = await fetch('/api/examiner/turn', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          topic_id: topicId,
          student_answer: answer,
          dialogue_history: dialogue
        })
      });
      const data = await res.json();
      setDialogue(data.dialogue_history || [
        ...dialogue,
        { role: 'student', text: answer },
        { role: 'examiner', text: data.examiner_message }
      ]);
      setCurrentTurn(data.turn || currentTurn + 1);
      setIsConcluded(data.is_concluded || false);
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
        <div className="bg-[#EFE6D5] px-6 py-4 border-b border-[#E2D9C8] flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-[#8B5A2B] text-white flex items-center justify-center shadow-xs">
              <BrainCircuit className="w-5 h-5" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="font-handwriting text-2xl font-bold text-ink-black">
                  My Examiner: Viva Voce
                </h3>
                <span className="text-[10px] px-2 py-0.2 rounded font-bold bg-[#8B5A2B] text-white">
                  {courseCode}
                </span>
              </div>
              <p className="text-xs text-ink-pencil font-sans truncate max-w-sm">
                Topic: {topicTitle} • Turn {currentTurn} of 4
              </p>
            </div>
          </div>

          <button
            onClick={onClose}
            className="p-1.5 rounded-full hover:bg-stone-200 text-ink-pencil transition"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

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
                  {isExaminer ? '👨‍🏫 Professor / Examiner' : '👨‍🎓 Candidate (You)'}
                </div>
                <div
                  className={`p-4 rounded-xl text-xs sm:text-sm max-w-[85%] shadow-xs leading-relaxed ${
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
              <span>Examiner is evaluating your answer...</span>
            </div>
          )}

          {isConcluded && (
            <div className="p-4 bg-emerald-50 rounded-xl border border-emerald-300 text-center space-y-2 mt-4">
              <CheckCircle className="w-6 h-6 text-emerald-700 mx-auto" />
              <h4 className="font-handwriting text-xl font-bold text-emerald-950">
                Viva Voce Concluded
              </h4>
              <p className="text-xs text-emerald-800 font-sans">
                Review the examiner's appraisal above. Revisit any weak terminology in your notes.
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
                className="p-3 bg-[#8B5A2B] hover:bg-[#704214] disabled:opacity-50 text-white rounded-xl shadow-xs transition"
              >
                <Send className="w-4 h-4" />
              </button>
            </div>
          ) : (
            <div className="flex items-center justify-between">
              <button
                onClick={startViva}
                className="px-4 py-2 bg-white border border-[#E2D9C8] hover:bg-stone-50 text-xs font-bold rounded-lg transition flex items-center gap-1.5"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                <span>Restart Viva</span>
              </button>
              <button
                onClick={onClose}
                className="px-5 py-2 bg-[#8B5A2B] text-white text-xs font-bold rounded-lg shadow-xs transition"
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
