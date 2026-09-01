function InterviewCard({ question, questionNumber, answer, onAnswerChange, onSubmit, isSubmitting }) {
  return <form className="interview-card" onSubmit={onSubmit}>
    <div className="question-topline"><span>Question {String(questionNumber).padStart(2, "0")}</span><span className="live-dot">Live session</span></div>
    <h1>{question?.question || "Loading question..."}</h1>
    <div className="question-tags">{[question?.topic, question?.skill, question?.project, question?.difficulty].filter(Boolean).map((item) => <span key={item}>{item}</span>)}</div>
    <div className="answer-heading"><label htmlFor="answer">Your answer</label><span>{answer.length} characters</span></div>
    <textarea id="answer" value={answer} onChange={(event) => onAnswerChange(event.target.value)} rows={9} disabled={isSubmitting} placeholder="Explain your approach, decisions, and trade-offs..." required />
    <div className="answer-footer"><small>Take a moment to structure your thinking.</small><button className="primary-action" type="submit" disabled={isSubmitting || !answer.trim()}>{isSubmitting ? "Evaluating..." : "Submit answer  →"}</button></div>
  </form>;
}
export default InterviewCard;
