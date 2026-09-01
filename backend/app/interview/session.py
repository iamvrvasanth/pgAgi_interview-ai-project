from datetime import datetime
from typing import Optional
from uuid import uuid4


class InterviewSession:

    def __init__(
        self,
        candidate=None,
        target_role: str = "",
    ):

        self.session_id = str(uuid4())

        self.created_at = datetime.utcnow().isoformat()

        self.updated_at = self.created_at

        self.candidate = candidate

        self.target_role = target_role

        # Current interview state
        self.current_question = None

        self.current_answer = None

        self.current_evaluation = None

        self.current_decision = None

        # Counters
        self.question_count = 0

        self.follow_up_count = 0

        # Session status
        self.status = "active"

    # =================================================
    # Question
    # =================================================

    def set_question(
        self,
        question: dict,
    ):

        self.current_question = question

        self.current_answer = None

        self.current_evaluation = None

        self.current_decision = None

        self.question_count += 1

        self._touch()

    # =================================================
    # Answer
    # =================================================

    def set_answer(
        self,
        answer: str,
    ):

        self.current_answer = answer

        self._touch()

    # =================================================
    # Evaluation
    # =================================================

    def set_evaluation(
        self,
        evaluation: dict,
    ):

        self.current_evaluation = evaluation

        self._touch()

    # =================================================
    # Decision
    # =================================================

    def set_decision(
        self,
        decision: dict,
    ):

        self.current_decision = decision

        self._touch()

    # =================================================
    # Follow-up
    # =================================================

    def increment_follow_up(self):

        self.follow_up_count += 1

        self._touch()

    # =================================================
    # Complete session
    # =================================================

    def complete(self):

        self.status = "completed"

        self._touch()

    # =================================================
    # Update timestamp
    # =================================================

    def _touch(self):

        self.updated_at = datetime.utcnow().isoformat()

    # =================================================
    # Convert to dictionary
    # =================================================

    def to_dict(self):

        candidate_data = None

        if self.candidate is not None:

            if hasattr(
                self.candidate,
                "model_dump",
            ):

                candidate_data = (
                    self.candidate.model_dump()
                )

            elif isinstance(
                self.candidate,
                dict,
            ):

                candidate_data = self.candidate

            else:

                candidate_data = str(
                    self.candidate
                )

        return {

            "session_id": self.session_id,

            "created_at": self.created_at,

            "updated_at": self.updated_at,

            "status": self.status,

            "target_role": self.target_role,

            "candidate": candidate_data,

            "current_question": (
                self.current_question
            ),

            "current_answer": (
                self.current_answer
            ),

            "current_evaluation": (
                self.current_evaluation
            ),

            "current_decision": (
                self.current_decision
            ),

            "question_count": (
                self.question_count
            ),

            "follow_up_count": (
                self.follow_up_count
            ),
        }