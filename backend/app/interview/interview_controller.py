from typing import Optional


class InterviewController:

    def __init__(
        self,
        question_generator,
        answer_evaluator,
    ):
        self.question_generator = question_generator
        self.answer_evaluator = answer_evaluator

    # =====================================================
    # START INTERVIEW
    # =====================================================

    def start(
        self,
        interview_context: dict,
    ) -> dict:

        if not interview_context:
            raise ValueError(
                "Interview context is not initialized."
            )

        generated = self.question_generator.generate(
            interview_context
        )

        return {
            "status": "question",
            "question_number": 1,
            "total_questions": 10,
            "question": generated,
        }

    # =====================================================
    # GENERATE QUESTION
    # =====================================================

    def generate_question(
        self,
        interview_context: dict,
        question_number: int,
    ) -> dict:

        if not interview_context:
            raise ValueError(
                "Interview context is not initialized."
            )

        if question_number < 1 or question_number > 10:
            raise ValueError(
                "Question number must be between 1 and 10."
            )

        generated = self.question_generator.generate(
            interview_context
        )

        return {
            "status": "question",
            "question_number": question_number,
            "total_questions": 10,
            "question": generated,
        }

    # =====================================================
    # SUBMIT ANSWER
    # =====================================================

    def submit_answer(
        self,
        interview_context: dict,
        question: dict,
        answer: str,
    ) -> dict:

        if not question:
            raise ValueError(
                "No active interview question."
            )

        answer = answer.strip()

        if not answer:
            return {
                "status": "error",
                "message": (
                    "Candidate answer cannot be empty."
                ),
            }

        question_text = question.get(
            "question",
            "",
        )

        # -------------------------------------------------
        # ONE GEMINI CALL
        # -------------------------------------------------

        evaluation = self.answer_evaluator.evaluate(
            interview_context=interview_context,
            question=question_text,
            answer=answer,
        )

        # -------------------------------------------------
        # FOLLOW-UP QUESTIONS DISABLED
        # -------------------------------------------------

        decision = {
            "decision": "continue",
            "reason": (
                "Proceed to the next main interview "
                "question. Follow-ups are disabled."
            ),
            "next_action": "next_question",
        }

        return {
            "status": "evaluated",
            "question": question,
            "answer": answer,
            "evaluation": evaluation,
            "decision": decision,
        }

    # =====================================================
    # CURRENT QUESTION
    # =====================================================

    def get_current_question(
        self,
        question: Optional[dict],
    ) -> Optional[dict]:

        return question

    # =====================================================
    # SUMMARY
    # =====================================================

    def get_summary(
        self,
        question_history: list,
    ) -> dict:

        if not question_history:
            return {
                "questions_answered": 0,
                "average_score": 0,
                "status": "not_started",
            }

        scores = []

        for turn in question_history:

            evaluation = turn.get(
                "evaluation",
                {},
            )

            score = evaluation.get(
                "score"
            )

            try:
                scores.append(
                    int(score)
                )
            except (
                TypeError,
                ValueError,
            ):
                pass

        average_score = 0

        if scores:
            average_score = round(
                sum(scores) / len(scores),
                2,
            )

        return {
            "questions_answered": len(
                question_history
            ),
            "average_score": average_score,
            "status": (
                "finished"
                if len(question_history) >= 10
                else "in_progress"
            ),
        }