import { useEffect, useState } from "react";
import { useLocation, useNavigate, useParams } from "react-router-dom";
import InterviewCard from "../components/InterviewCard";
import ProgressBar from "../components/ProgressBar";
import { getInterview, submitAnswer } from "../services/api";

function Interview() {
  const { sessionId } = useParams(); const location = useLocation(); const navigate = useNavigate();
  const [data, setData] = useState(location.state?.session || null); const [answer, setAnswer] = useState(""); const [loading, setLoading] = useState(!data); const [isSubmitting, setIsSubmitting] = useState(false); const [error, setError] = useState("");
  useEffect(() => { if (data) return; getInterview(sessionId).then(setData).catch((err) => setError(err.message)).finally(() => setLoading(false)); }, [data, sessionId]);
  const handleSubmit = async (event) => { event.preventDefault(); if (!answer.trim()) { setError("Please enter an answer before submitting."); return; } setIsSubmitting(true); setError(""); try { const result = await submitAnswer(sessionId, answer.trim()); if (result.status === "completed") { navigate(`/report/${sessionId}`, { state: { report: result.report } }); } else { setData(result); setAnswer(""); } } catch (err) { setError(err.message); } finally { setIsSubmitting(false); } };
  if (loading) return <main className="state-page"><p>Loading interview...</p></main>;
  if (error && !data) return <main className="state-page"><p role="alert">{error}</p></main>;
  return <main className="interview-page"><div className="interview-shell"><header className="interview-header"><div className="brand-mark"><span>pg</span>AGI <i>INTERVIEW LAB</i></div><div className="session-label">Technical interview <b>●</b></div></header><div className="interview-body"><div className="interview-context"><span className="eyebrow">Adaptive interview</span><h2>Show how you think.</h2><p>Answer with the context from your work. Specific decisions make strong answers.</p></div><ProgressBar questionNumber={data?.question_number} totalQuestions={data?.total_questions} />{error && <p className="form-error" role="alert">{error}</p>}<InterviewCard question={data?.question} questionNumber={data?.question_number} answer={answer} onAnswerChange={setAnswer} onSubmit={handleSubmit} isSubmitting={isSubmitting} /></div></div></main>;
}
export default Interview;
