function ProgressBar({ questionNumber, totalQuestions }) {
  const total = Number(totalQuestions) || 0;
  const current = Math.min(Math.max(Number(questionNumber) || 0, 0), total);
  const progress = total ? (current / total) * 100 : 0;
  return <div className="progress-wrap" aria-label={`Question ${current} of ${total}`}>
    <div className="progress-label"><span>Interview progress</span><strong>{String(current).padStart(2, "0")} <em>/ {String(total).padStart(2, "0")}</em></strong></div>
    <div className="progress-track"><div className="progress-fill" style={{ width: `${progress}%` }} /></div>
  </div>;
}
export default ProgressBar;
