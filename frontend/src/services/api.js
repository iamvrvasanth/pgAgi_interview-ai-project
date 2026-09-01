const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      headers: options.body instanceof FormData
        ? (options.headers || {})
        : { "Content-Type": "application/json", ...(options.headers || {}) },
    });
  } catch {
    throw new Error("The backend is unavailable. Please try again.");
  }

  let payload = null;
  try { payload = await response.json(); } catch {
    if (!response.ok) throw new Error(`Backend request failed (${response.status}).`);
  }
  if (!response.ok) {
    const detail = payload?.detail;
    const message = Array.isArray(detail) ? detail.map((item) => item.msg).join(" ") : detail;
    throw new Error(message || `Backend request failed (${response.status}).`);
  }
  return payload;
}

export function startInterview(body) {
  const formData = new FormData();
  formData.append("candidate_name", body.candidateName);
  formData.append("target_role", body.targetRole);
  formData.append("resume", body.resumeFile);
  return request("/interview/start", { method: "POST", body: formData });
}

export function submitAnswer(sessionId, answer) {
  return request(`/interview/${encodeURIComponent(sessionId)}/answer`, {
    method: "POST",
    body: JSON.stringify({ answer }),
  });
}

export function getInterview(sessionId) {
  return request(`/interview/${encodeURIComponent(sessionId)}`);
}
