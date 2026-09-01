import { useState } from "react";
import { useNavigate } from "react-router-dom";
import SetupForm from "../components/SetupForm";
import { startInterview } from "../services/api";

function Home() {
  const navigate = useNavigate(); const [error, setError] = useState(""); const [isSubmitting, setIsSubmitting] = useState(false);
  const handleSubmit = async (body) => { setIsSubmitting(true); setError(""); try { const data = await startInterview(body); if (!data?.session_id) throw new Error("The backend did not return a session ID."); localStorage.setItem("session_id", data.session_id); navigate(`/interview/${data.session_id}`, { state: { session: data } }); } catch (err) { setError(err.message); } finally { setIsSubmitting(false); } };
  return <main className="home-page"><div className="home-shell"><div className="brand-mark"><span>pg</span>AGI <i>INTERVIEW LAB</i></div><div className="home-grid"><section className="home-intro"><p className="eyebrow">Resume-led technical screening</p><h1>Turn your experience into a sharper interview.</h1><p className="intro-copy">Upload your resume and practice a thoughtful, project-focused conversation built around what you actually know.</p><div className="intro-notes"><span><b>01</b> Resume analysis</span><span><b>02</b> Adaptive questions</span><span><b>03</b> Clear feedback</span></div></section><section className="setup-panel"><div className="panel-heading"><span className="panel-kicker">New session</span><span className="secure-note">Private by design</span></div><SetupForm onSubmit={handleSubmit} isSubmitting={isSubmitting} />{isSubmitting && <p className="status-note">Analyzing resume and preparing your interview...</p>}{error && <p className="form-error" role="alert">{error}</p>}</section></div></div></main>;
}
export default Home;
