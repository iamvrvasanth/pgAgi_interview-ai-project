function ReportCard({ result, index }) {
  const evaluation = result.evaluation || result;
  const question = result.question || {};
  return <article style={{ background: "white", padding: 20, borderRadius: 10 }}>
    <h3>Question {result.question_number || index + 1}</h3><p>{question.question || result.question}</p>
    <p>{question.topic || result.topic || "General"} · {question.skill || result.skill || ""}</p>
    <strong>Score: {evaluation.score ?? result.score ?? 0}/10</strong>
    <p>Technical correctness: {evaluation.technical_correctness ?? "Not provided"}</p><p>Relevance: {evaluation.relevance ?? "Not provided"}</p>
    <p>Depth: {evaluation.depth ?? "Not provided"}</p><p>Clarity: {evaluation.clarity ?? "Not provided"}</p>
  </article>;
}
export default ReportCard;
