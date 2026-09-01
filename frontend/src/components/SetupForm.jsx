import { useState } from "react";

function SetupForm({ onSubmit, isSubmitting }) {
  const [name, setName] = useState("");
  const [targetRole, setTargetRole] = useState("Machine Learning Engineer");
  const [resumeFile, setResumeFile] = useState(null);
  const [error, setError] = useState("");

  const submit = (event) => {
    event.preventDefault();
    if (!resumeFile) { setError("Please select your PDF or DOCX resume."); return; }
    if (!name.trim() || !targetRole.trim()) { setError("Name and target role are required."); return; }
    setError("");
    onSubmit({ candidateName: name.trim(), targetRole, resumeFile });
  };

  const handleFileChange = (event) => {
    const file = event.target.files?.[0] || null;
    if (file && !/\.(pdf|docx)$/i.test(file.name)) {
      setResumeFile(null);
      setError("Resume must be a PDF or DOCX file.");
      return;
    }
    if (file && file.size > 10 * 1024 * 1024) {
      setResumeFile(null);
      setError("Resume file must be 10 MB or smaller.");
      return;
    }
    setResumeFile(file);
    setError("");
  };

  return <form className="setup-form" onSubmit={submit}>
    <label className="field-label">Resume <span>PDF or DOCX · max 10 MB</span>
      <div className={`upload-zone${resumeFile ? " upload-zone--ready" : ""}`}>
        <span className="upload-icon">↑</span>
        <strong>{resumeFile ? resumeFile.name : "Choose your resume"}</strong>
        <small>{resumeFile ? "Resume ready for analysis ✓" : "Drag and drop or browse your files"}</small>
        <input type="file" accept=".pdf,.docx,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document" onChange={handleFileChange} disabled={isSubmitting} />
      </div>
    </label>
    <label className="field-label">Candidate name
      <input value={name} onChange={(event) => setName(event.target.value)} placeholder="e.g. Vasanth V R" />
    </label>
    <label className="field-label">Target role
      <select value={targetRole} onChange={(event) => setTargetRole(event.target.value)}><option>Machine Learning Engineer</option><option>AI Engineer</option><option>Data Scientist</option><option>NLP Engineer</option><option>Software Engineer</option></select>
    </label>
    {error && <p className="form-error" role="alert">{error}</p>}
    <button className="primary-action" type="submit" disabled={isSubmitting}>{isSubmitting ? "Analyzing resume..." : "Start interview  →"}</button>
  </form>;
}
export default SetupForm;
