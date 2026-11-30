import React, { useState } from 'react';
import { Question, QuizResult } from '../types';
import { CheckCircle2, XCircle, AlertCircle, ArrowRight, RotateCcw, HelpCircle, Award } from 'lucide-react';

interface QuizViewProps {
  topicTitle: string;
  courseCode: string;
  questions: Question[];
  onSubmitQuiz: (answers: { question_id: string; user_answer: string }[]) => Promise<QuizResult>;
  onBackToNotebook: () => void;
}

export const QuizView: React.FC<QuizViewProps> = ({
  topicTitle,
  courseCode,
  questions,
  onSubmitQuiz,
  onBackToNotebook
}) => {
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState<QuizResult | null>(null);

  const handleSelectOption = (qId: string, option: string) => {
    if (result) return;
    setAnswers(prev => ({ ...prev, [qId]: option }));
  };

  const handleTextChange = (qId: string, text: string) => {
    if (result) return;
    setAnswers(prev => ({ ...prev, [qId]: text }));
  };

  const handleSubmit = async () => {
    const payload = questions.map(q => ({
      question_id: q.id,
      user_answer: answers[q.id] || ''
    }));
    setSubmitting(true);
    try {
      const res = await onSubmitQuiz(payload);
      setResult(res);
    } catch (e) {
      alert("Failed to submit quiz. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const handleRetry = () => {
    setAnswers({});
    setResult(null);
  };

  if (questions.length === 0) {
    return (
      <div className="max-w-2xl mx-auto p-12 text-center bg-[#FAF6EE] rounded-xl border border-[#E2D9C8] mt-8">
        <HelpCircle className="w-12 h-12 text-ink-pencil mx-auto mb-3" />
        <h3 className="font-handwriting text-3xl font-bold text-ink-black mb-2">No Questions Generated Yet</h3>
        <p className="text-xs text-ink-pencil font-sans mb-4">
          Open a topic in your notebook to automatically generate examination questions.
        </p>
        <button
          onClick={onBackToNotebook}
          className="px-5 py-2.5 bg-[#8B5A2B] text-white text-xs font-bold rounded-lg shadow-sm"
        >
          Return to Notebook
        </button>
      </div>
    );
  }

  return (
    <div className="max-w-3xl mx-auto py-8 px-4 space-y-6">
      {/* Quiz Header */}
      <div className="bg-[#FAF6EE] p-5 rounded-xl border border-[#E2D9C8] shadow-xs flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <span className="text-xs font-bold px-2 py-0.5 rounded-md bg-[#8B5A2B] text-white font-sans">
            {courseCode}
          </span>
          <h2 className="font-handwriting text-3xl font-bold text-ink-black mt-1">
            Topic Self-Assessment Quiz
          </h2>
          <p className="text-xs text-ink-pencil font-sans truncate max-w-md">
            {topicTitle} • {questions.length} Questions
          </p>
        </div>

        {result && (
          <div className="flex items-center gap-3 bg-white p-3 rounded-lg border border-[#E2D9C8]">
            <div className="w-10 h-10 rounded-full bg-amber-100 flex items-center justify-center font-bold text-amber-900 text-sm">
              {result.percentage}%
            </div>
            <div>
              <div className="text-[10px] text-ink-pencil font-medium uppercase">Score</div>
              <div className="text-xs font-bold text-ink-black">{result.score} / {result.total_questions} marks</div>
            </div>
          </div>
        )}
      </div>

      {/* Question Cards List */}
      <div className="space-y-6">
        {questions.map((q, idx) => {
          const userAns = answers[q.id] || '';
          const resDetail = result?.results.find(r => r.question_id === q.id);

          return (
            <div
              key={q.id}
              className={`p-6 rounded-xl border transition shadow-xs ${
                resDetail
                  ? resDetail.is_correct
                    ? 'bg-emerald-50/50 border-emerald-300'
                    : 'bg-red-50/50 border-red-300'
                  : 'bg-white border-[#E2D9C8]'
              }`}
            >
              {/* Question Number & Type Badge */}
              <div className="flex items-center justify-between mb-3 text-xs font-sans text-ink-pencil">
                <span className="font-bold text-ink-black">Question {idx + 1} of {questions.length}</span>
                <div className="flex items-center gap-2">
                  <span className="uppercase text-[10px] px-2 py-0.5 rounded-md bg-[#EFE6D5] text-[#78350F] font-semibold">
                    {q.question_type.replace('_', ' ')}
                  </span>
                  <span className="capitalize text-[10px] px-2 py-0.5 rounded-md bg-stone-100 text-stone-700">
                    {q.difficulty}
                  </span>
                </div>
              </div>

              {/* Question Text */}
              <p className="font-serif text-base text-ink-black font-semibold mb-4 leading-relaxed">
                {q.question_text}
              </p>

              {/* MCQ Options */}
              {q.question_type === 'mcq' && q.options && q.options.length > 0 && (
                <div className="space-y-2.5 font-sans">
                  {q.options.map((opt, oIdx) => {
                    const isSelected = userAns === opt;
                    const isCorrectOpt = resDetail && (opt.toLowerCase() === q.correct_answer.toLowerCase() || opt.startsWith(q.correct_answer));

                    return (
                      <div
                        key={oIdx}
                        onClick={() => handleSelectOption(q.id, opt)}
                        className={`cursor-pointer p-3 rounded-lg border text-xs sm:text-sm font-medium transition flex items-center justify-between ${
                          isSelected
                            ? 'bg-[#8B5A2B]/10 border-[#8B5A2B] text-ink-black font-semibold'
                            : 'bg-[#FAF6EE]/50 border-[#E2D9C8] text-ink-pen hover:bg-[#FAF6EE]'
                        } ${isCorrectOpt ? 'bg-emerald-100 border-emerald-500 font-bold' : ''}`}
                      >
                        <span>{opt}</span>
                        {isSelected && !resDetail && (
                          <span className="w-2.5 h-2.5 rounded-full bg-[#8B5A2B]" />
                        )}
                        {resDetail && isCorrectOpt && (
                          <CheckCircle2 className="w-4 h-4 text-emerald-700" />
                        )}
                        {resDetail && isSelected && !resDetail.is_correct && (
                          <XCircle className="w-4 h-4 text-red-600" />
                        )}
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Written or Fill In Gap Input */}
              {q.question_type !== 'mcq' && (
                <div className="space-y-2 font-sans">
                  <textarea
                    rows={3}
                    disabled={!!result}
                    value={userAns}
                    onChange={(e) => handleTextChange(q.id, e.target.value)}
                    placeholder={q.question_type === 'fill_in_the_gap' ? "Type the missing scientific term here..." : "Type your detailed written answer here..."}
                    className="w-full p-3 text-xs sm:text-sm rounded-lg border border-[#D5CBB8] bg-[#FAF6EE]/40 focus:bg-white focus:outline-none focus:ring-2 focus:ring-[#8B5A2B] font-serif leading-relaxed"
                  />
                </div>
              )}

              {/* Results & Explanation Feedback */}
              {resDetail && (
                <div className="mt-4 pt-3 border-t border-ink-pen/10 text-xs font-sans space-y-1.5">
                  <div className="flex items-center gap-1.5 font-bold">
                    {resDetail.is_correct ? (
                      <span className="text-emerald-700 flex items-center gap-1">
                        <CheckCircle2 className="w-4 h-4" /> Correct Answer (+{resDetail.marks_awarded} marks)
                      </span>
                    ) : (
                      <span className="text-red-700 flex items-center gap-1">
                        <XCircle className="w-4 h-4" /> Incorrect
                      </span>
                    )}
                  </div>
                  {!resDetail.is_correct && (
                    <div className="text-ink-black font-semibold">
                      Model Answer: <span className="font-serif font-normal">{q.correct_answer}</span>
                    </div>
                  )}
                  <p className="text-ink-pen font-serif text-xs leading-relaxed bg-white/80 p-2.5 rounded-md border border-[#E2D9C8]">
                    <span className="font-bold font-sans">Lecturer Explanation: </span>
                    {q.explanation}
                  </p>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {/* Action Footer */}
      <div className="bg-[#FAF6EE] p-5 rounded-xl border border-[#E2D9C8] flex flex-col sm:flex-row items-center justify-between gap-4 shadow-xs">
        <button
          onClick={onBackToNotebook}
          className="text-xs font-semibold text-ink-pencil hover:text-ink-black transition"
        >
          ← Back to Study Notes
        </button>

        {!result ? (
          <button
            onClick={handleSubmit}
            disabled={submitting}
            className="w-full sm:w-auto px-6 py-2.5 bg-[#8B5A2B] hover:bg-[#704214] text-white text-xs font-bold rounded-lg shadow-md transition flex items-center justify-center gap-2"
          >
            {submitting ? 'Evaluating Answers...' : 'Submit Answers for Marking'}
            <ArrowRight className="w-4 h-4" />
          </button>
        ) : (
          <div className="flex items-center gap-2 w-full sm:w-auto">
            <button
              onClick={handleRetry}
              className="px-4 py-2 bg-white border border-[#E2D9C8] hover:bg-stone-50 text-xs font-bold rounded-lg transition flex items-center gap-1.5"
            >
              <RotateCcw className="w-3.5 h-3.5" />
              <span>Retry Quiz</span>
            </button>
            <button
              onClick={onBackToNotebook}
              className="px-5 py-2 bg-[#8B5A2B] text-white text-xs font-bold rounded-lg shadow-xs transition"
            >
              Done: Continue Studying
            </button>
          </div>
        )}
      </div>
    </div>
  );
};
