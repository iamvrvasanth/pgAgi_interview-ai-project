from datetime import datetime
from contextvars import ContextVar
from uuid import uuid4


# Appwrite functions may execute requests in different workers. The function
# adapter installs a request-local session map loaded from Appwrite TablesDB.
_request_sessions = ContextVar("interview_sessions", default=None)


class InterviewSessionManager:

    # =====================================================
    # Interview configuration
    # =====================================================

    TOTAL_QUESTIONS = 10

    def __init__(self):
        self._sessions = {}

    @property
    def sessions(self):
        request_sessions = _request_sessions.get()
        return request_sessions if request_sessions is not None else self._sessions

    @staticmethod
    def use_sessions(sessions):
        return _request_sessions.set(sessions)

    @staticmethod
    def reset_sessions(token):
        _request_sessions.reset(token)

    # =====================================================
    # Create session
    # =====================================================

    def create_session(
        self,
        target_role: str,
        candidate=None,
    ) -> dict:

        session_id = str(uuid4())
        now = datetime.utcnow().isoformat()

        session = {
            "session_id": session_id,
            "created_at": now,
            "updated_at": now,

            "status": "active",

            "target_role": target_role,
            "candidate": candidate.model_dump(mode="json") if hasattr(candidate, "model_dump") else candidate,

            # Completed question history
            "questions": [],

            # Current question state
            "current_question": None,
            "current_answer": None,
            "current_evaluation": None,
            "current_decision": None,

            # Question tracking
            "question_count": 0,
            "total_questions": self.TOTAL_QUESTIONS,

            # Follow-ups disabled
            "follow_up_count": 0,
        }

        self.sessions[session_id] = session

        return session

    # =====================================================
    # Save question
    # =====================================================

    def save_question(
        self,
        session_id: str,
        question: dict,
    ):

        session = self._get_session(session_id)

        if session["status"] != "active":
            raise ValueError(
                "Interview session is already completed."
            )

        if session["question_count"] >= self.TOTAL_QUESTIONS:
            raise ValueError(
                f"Maximum of {self.TOTAL_QUESTIONS} "
                "questions reached."
            )

        session["current_question"] = question
        session["current_answer"] = None
        session["current_evaluation"] = None
        session["current_decision"] = None

        session["question_count"] += 1

        self._update_timestamp(session)

    # =====================================================
    # Save answer
    # =====================================================

    def save_answer(
        self,
        session_id: str,
        answer: str,
    ):

        session = self._get_session(session_id)

        if session["status"] != "active":
            raise ValueError(
                "Interview session is already completed."
            )

        if session["current_question"] is None:
            raise ValueError(
                "No active question."
            )

        if not answer or not answer.strip():
            raise ValueError(
                "Candidate answer cannot be empty."
            )

        session["current_answer"] = answer.strip()

        self._update_timestamp(session)

    # =====================================================
    # Save evaluation
    # =====================================================

    def save_evaluation(
        self,
        session_id: str,
        evaluation: dict,
    ):

        session = self._get_session(session_id)

        if session["current_answer"] is None:
            raise ValueError(
                "Candidate answer is missing."
            )

        session["current_evaluation"] = evaluation

        self._update_timestamp(session)

    # =====================================================
    # Save decision
    # =====================================================

    def save_decision(
        self,
        session_id: str,
        decision: dict,
    ):

        session = self._get_session(session_id)

        session["current_decision"] = decision

        # Follow-up questions disabled
        session["follow_up_count"] = 0

        self._update_timestamp(session)

    # =====================================================
    # Finish current question
    # =====================================================

    def finish_question(
        self,
        session_id: str,
    ) -> dict:

        session = self._get_session(session_id)

        if session["current_question"] is None:
            raise ValueError(
                "No current question."
            )

        if session["current_answer"] is None:
            raise ValueError(
                "Candidate answer is missing."
            )

        if session["current_evaluation"] is None:
            raise ValueError(
                "Evaluation is missing."
            )

        question_record = {
            "question_number": session["question_count"],

            "question": session["current_question"],

            "answer": session["current_answer"],

            "evaluation": session["current_evaluation"],

            "decision": session["current_decision"],
        }

        session["questions"].append(
            question_record
        )

        self._update_timestamp(session)

        return question_record

    # =====================================================
    # Check if more questions are required
    # =====================================================

    def has_more_questions(
        self,
        session_id: str,
    ) -> bool:

        session = self._get_session(session_id)

        return (
            session["question_count"]
            < self.TOTAL_QUESTIONS
        )

    # =====================================================
    # Get remaining question count
    # =====================================================

    def remaining_questions(
        self,
        session_id: str,
    ) -> int:

        session = self._get_session(session_id)

        return max(
            0,
            self.TOTAL_QUESTIONS
            - session["question_count"]
        )

    # =====================================================
    # Complete session
    # =====================================================

    def complete_session(
        self,
        session_id: str,
        force: bool = False,
    ) -> dict:

        session = self._get_session(session_id)

        if session["status"] == "completed":
            return session

        # Normal completion requires all questions.
        if (
            session["question_count"]
            < self.TOTAL_QUESTIONS
            and not force
        ):

            raise ValueError(
                f"Interview requires "
                f"{self.TOTAL_QUESTIONS} questions. "
                f"Only "
                f"{session['question_count']} "
                f"completed."
            )

        session["status"] = "completed"

        self._update_timestamp(session)

        return session

    # =====================================================
    # Get session
    # =====================================================

    def get_session(
        self,
        session_id: str,
    ) -> dict:

        return self._get_session(session_id)

    # =====================================================
    # Internal session lookup
    # =====================================================

    def _get_session(
        self,
        session_id: str,
    ) -> dict:

        if session_id not in self.sessions:
            raise ValueError(
                f"Interview session not found: "
                f"{session_id}"
            )

        return self.sessions[session_id]

    # =====================================================
    # Update timestamp
    # =====================================================

    def _update_timestamp(
        self,
        session: dict,
    ):

        session["updated_at"] = (
            datetime.utcnow().isoformat()
        )
