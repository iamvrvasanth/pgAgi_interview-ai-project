from typing import Optional

from app.interview.session_manager import (
    InterviewSessionManager,
)

from app.interview.planner import (
    QuestionPlanner,
)

from app.interview.retriever import (
    InterviewRetriever,
)

from app.interview.context_builder import (
    InterviewContextBuilder,
)

from app.interview.question_generator import (
    InterviewQuestionGenerator,
)

from app.interview.answer_evaluator import (
    InterviewAnswerEvaluator,
)

from app.interview.result_generator import (
    InterviewResultGenerator,
)


class InterviewController:

    TOTAL_QUESTIONS = 10

    def __init__(self):

        self.session_manager = (
            InterviewSessionManager()
        )

        self.planner = QuestionPlanner()

        self.retriever = InterviewRetriever()

        self.context_builder = InterviewContextBuilder()

        self.question_generator = (
            InterviewQuestionGenerator()
        )

        self.answer_evaluator = (
            InterviewAnswerEvaluator()
        )

        self.result_generator = (
            InterviewResultGenerator()
        )

    # =====================================================
    # CREATE INTERVIEW
    # =====================================================

    def create_interview(
        self,
        target_role: str,
        candidate=None,
    ) -> dict:

        session = (
            self.session_manager.create_session(
                target_role=target_role,
                candidate=candidate,
            )
        )

        session_id = session["session_id"]

        # ---------------------------------------------
        # Generate FIRST question
        # ---------------------------------------------

        question = self._generate_first_question(
            session
        )

        self.session_manager.save_question(
            session_id=session_id,
            question=question,
        )

        updated_session = (
            self.session_manager.get_session(
                session_id
            )
        )

        return {
            "session_id": session_id,
            "question_number": 1,
            "total_questions": self.TOTAL_QUESTIONS,
            "question": question,
        }

    # =====================================================
    # GENERATE FIRST QUESTION
    # =====================================================

    def _generate_first_question(
        self,
        session: dict,
    ) -> dict:

        candidate = session.get(
            "candidate"
        )

        target_role = session.get(
            "target_role"
        )

        # ---------------------------------------------
        # Select first question
        # ---------------------------------------------

        plan = self.planner.select_first_question(
            candidate
        )

        # ---------------------------------------------
        # Retrieve knowledge
        # ---------------------------------------------

        retrieval_result = (
            self.retriever.retrieve(
                candidate=candidate,
                plan=plan,
                top_k=5,
            )
        )

        # ---------------------------------------------
        # Build context
        # ---------------------------------------------

        context = (
            self.context_builder.build(
                candidate=candidate,
                plan=plan,
                retrieval_result=retrieval_result,
            )
        )

        # Add role if supported by context
        if isinstance(context, dict):
            context["target_role"] = target_role

        # ---------------------------------------------
        # Generate question
        # ---------------------------------------------

        generated = (
            self.question_generator.generate(
                context
            )
        )

        return generated

    # =====================================================
    # SUBMIT ANSWER
    # =====================================================

    def submit_answer(
        self,
        session_id: str,
        interview_context: Optional[dict],
        answer: str,
    ) -> dict:

        # ---------------------------------------------
        # Get session
        # ---------------------------------------------

        session = (
            self.session_manager.get_session(
                session_id
            )
        )

        # ---------------------------------------------
        # Validate session
        # ---------------------------------------------

        if session["status"] != "active":

            raise ValueError(
                "Interview session is already completed."
            )

        # ---------------------------------------------
        # Validate current question
        # ---------------------------------------------

        question = session.get(
            "current_question"
        )

        if question is None:

            raise ValueError(
                "No active interview question."
            )

        # ---------------------------------------------
        # Validate answer
        # ---------------------------------------------

        if answer is None:
            raise ValueError(
                "Candidate answer cannot be empty."
            )

        answer = answer.strip()

        if not answer:

            raise ValueError(
                "Candidate answer cannot be empty."
            )

        # ---------------------------------------------
        # Current question number
        # ---------------------------------------------

        current_question_number = (
            self._get_current_question_number(
                session
            )
        )

        # ---------------------------------------------
        # Actual question text
        # ---------------------------------------------

        question_text = question.get(
            "question",
            "",
        )

        # ---------------------------------------------
        # Build evaluation context
        # ---------------------------------------------

        if interview_context is None:
            interview_context = (
                self._build_current_context(
                    session
                )
            )

        # ---------------------------------------------
        # SAVE ANSWER
        # ---------------------------------------------

        self.session_manager.save_answer(
            session_id=session_id,
            answer=answer,
        )

        # ---------------------------------------------
        # EVALUATE ANSWER
        # ---------------------------------------------

        evaluation = (
            self.answer_evaluator.evaluate(
                interview_context=interview_context,
                question=question_text,
                answer=answer,
            )
        )

        # ---------------------------------------------
        # SAVE EVALUATION
        # ---------------------------------------------

        self.session_manager.save_evaluation(
            session_id=session_id,
            evaluation=evaluation,
        )

        # ---------------------------------------------
        # IMPORTANT:
        #
        # Follow-up questions are DISABLED.
        #
        # Even if Gemini returns:
        #
        # follow_up_question
        #
        # we IGNORE it.
        # ---------------------------------------------

        # ---------------------------------------------
        # FINISH CURRENT QUESTION
        # ---------------------------------------------

        record = (
            self.session_manager.finish_question(
                session_id
            )
        )

        # ---------------------------------------------
        # CHECK IF THIS WAS QUESTION 10
        # ---------------------------------------------

        updated_session = (
            self.session_manager.get_session(
                session_id
            )
        )

        completed_questions = len(
            updated_session.get(
                "questions",
                [],
            )
        )

        if completed_questions >= self.TOTAL_QUESTIONS:

            # -----------------------------------------
            # COMPLETE INTERVIEW
            # -----------------------------------------

            final_session = (
                self.session_manager.complete_session(
                    session_id
                )
            )

            # -----------------------------------------
            # Generate final report
            # -----------------------------------------

            report = (
                self.result_generator.generate(
                    final_session
                )
            )

            return {
                "status": "completed",
                "session_id": session_id,
                "question_number": (
                    current_question_number
                ),
                "total_questions": (
                    self.TOTAL_QUESTIONS
                ),
                "evaluation": evaluation,
                "record": record,
                "report": report,
            }

        # ---------------------------------------------
        # INTERVIEW CONTINUES
        # ---------------------------------------------

        decision = {
            "decision": "continue",
            "reason": (
                "Proceed to the next main interview "
                "question. Follow-up questions are "
                "disabled."
            ),
            "next_action": "next_question",
        }

        self.session_manager.save_decision(
            session_id=session_id,
            decision=decision,
        )

        # ---------------------------------------------
        # Generate NEXT MAIN question
        # ---------------------------------------------

        next_question = (
            self._generate_next_question(
                updated_session
            )
        )

        # ---------------------------------------------
        # Save next question
        # ---------------------------------------------

        self.session_manager.save_question(
            session_id=session_id,
            question=next_question,
        )

        # ---------------------------------------------
        # Get final updated session
        # ---------------------------------------------

        final_updated_session = (
            self.session_manager.get_session(
                session_id
            )
        )

        next_question_number = (
            self._get_current_question_number(
                final_updated_session
            )
        )

        return {
            "status": "active",
            "session_id": session_id,
            "question_number": next_question_number,
            "total_questions": self.TOTAL_QUESTIONS,
            "evaluation": evaluation,
            "decision": decision,
            "question": next_question,
        }

    # =====================================================
    # GENERATE NEXT MAIN QUESTION
    # =====================================================

    def _generate_next_question(
        self,
        session: dict,
    ) -> dict:

        candidate = session.get(
            "candidate"
        )

        target_role = session.get(
            "target_role"
        )

        # ---------------------------------------------
        # Determine next question number
        # ---------------------------------------------

        question_number = (
            self._get_next_question_number(
                session
            )
        )

        # ---------------------------------------------
        # Previous questions
        # ---------------------------------------------

        previous_questions = session.get(
            "questions",
            [],
        )

        # ---------------------------------------------
        # Previous evaluations
        # ---------------------------------------------

        previous_evaluations = []

        for item in previous_questions:

            evaluation = item.get(
                "evaluation"
            )

            if evaluation:
                previous_evaluations.append(
                    evaluation
                )

        # ---------------------------------------------
        # SELECT NEXT QUESTION PLAN
        #
        # IMPORTANT:
        # question_number is explicitly passed.
        #
        # This fixes:
        #
        # select_question()
        # missing question_number
        # ---------------------------------------------

        plan = (
            self.planner.select_next_question(
                candidate=candidate,
                target_role=target_role,
                session=session,
                question_number=question_number,
                previous_questions=(
                    previous_questions
                ),
                previous_evaluations=(
                    previous_evaluations
                ),
            )
        )

        # ---------------------------------------------
        # RETRIEVE KNOWLEDGE
        # ---------------------------------------------

        retrieval_result = (
            self.retriever.retrieve(
                candidate=candidate,
                plan=plan,
                top_k=5,
            )
        )

        # ---------------------------------------------
        # BUILD CONTEXT
        # ---------------------------------------------

        context = (
            self.context_builder.build(
                candidate=candidate,
                plan=plan,
                retrieval_result=retrieval_result,
            )
        )

        if isinstance(context, dict):

            context["target_role"] = (
                target_role
            )

            context["question_number"] = (
                question_number
            )

            context["previous_questions"] = (
                previous_questions
            )

            context["previous_evaluations"] = (
                previous_evaluations
            )

        # ---------------------------------------------
        # GENERATE MAIN QUESTION
        # ---------------------------------------------

        generated = (
            self.question_generator.generate(
                context
            )
        )

        # ---------------------------------------------
        # FORCE question type to main question
        #
        # This prevents evaluator follow-up
        # information from becoming the next question.
        # ---------------------------------------------

        if isinstance(generated, dict):

            generated["question_type"] = (
                "resume_project"
                if not generated.get(
                    "question_type"
                )
                else generated[
                    "question_type"
                ]
            )

        return generated

    # =====================================================
    # GET CURRENT QUESTION NUMBER
    # =====================================================

    def _get_current_question_number(
        self,
        session: dict,
    ) -> int:

        # ---------------------------------------------
        # Prefer session question_count
        # ---------------------------------------------

        question_count = session.get(
            "question_count"
        )

        if isinstance(
            question_count,
            int,
        ) and question_count > 0:

            return question_count

        # ---------------------------------------------
        # Fallback to number of questions
        # ---------------------------------------------

        questions = session.get(
            "questions",
            [],
        )

        if questions:

            return len(questions)

        return 1

    # =====================================================
    # GET NEXT QUESTION NUMBER
    # =====================================================

    def _get_next_question_number(
        self,
        session: dict,
    ) -> int:

        current_number = (
            self._get_current_question_number(
                session
            )
        )

        return current_number + 1

    # =====================================================
    # BUILD CURRENT CONTEXT
    # =====================================================

    def _build_current_context(
        self,
        session: dict,
    ) -> dict:

        question = session.get(
            "current_question"
        )

        if question is None:
            question = {}

        return {
            "candidate": session.get(
                "candidate"
            ),

            "target_role": session.get(
                "target_role"
            ),

            "question_plan": {

                "topic": question.get(
                    "topic"
                ),

                "skill": question.get(
                    "skill"
                ),

                "difficulty": question.get(
                    "difficulty"
                ),

                "question_type": question.get(
                    "question_type"
                ),

                "project": question.get(
                    "project"
                ),
            },

            "project": {
                "candidate_claims": []
            },

            "retrieved_knowledge": [],

            "question_number": (
                self._get_current_question_number(
                    session
                )
            ),
        }

    # =====================================================
    # GET PROGRESS
    # =====================================================

    def get_progress(
        self,
        session_id: str,
    ) -> dict:

        session = (
            self.session_manager.get_session(
                session_id
            )
        )

        questions = session.get(
            "questions",
            [],
        )

        completed = len(questions)

        total = session.get(
            "total_questions",
            self.TOTAL_QUESTIONS,
        )

        remaining = max(
            0,
            total - completed,
        )

        progress_percent = 0

        if total > 0:

            progress_percent = int(
                (
                    completed
                    / total
                )
                * 100
            )

        return {
            "session_id": session_id,
            "completed_questions": completed,
            "total_questions": total,
            "remaining_questions": remaining,
            "status": session.get(
                "status"
            ),
            "progress_percent": (
                progress_percent
            ),
        }

    # =====================================================
    # COMPLETE INTERVIEW
    # =====================================================

    def complete_interview(
        self,
        session_id: str,
    ) -> dict:

        session = (
            self.session_manager.get_session(
                session_id
            )
        )

        questions = session.get(
            "questions",
            [],
        )

        completed = len(questions)

        total = session.get(
            "total_questions",
            self.TOTAL_QUESTIONS,
        )

        if completed < total:

            raise ValueError(
                f"Interview requires {total} "
                f"completed questions. "
                f"Only {completed} completed."
            )

        if session.get(
            "status"
        ) == "completed":

            return session

        return (
            self.session_manager.complete_session(
                session_id
            )
        )

    # =====================================================
    # GET FINAL RESULT
    # =====================================================

    def get_final_result(
        self,
        session_id: str,
    ) -> dict:

        session = (
            self.session_manager.get_session(
                session_id
            )
        )

        if session.get(
            "status"
        ) != "completed":

            raise ValueError(
                "Interview has not been completed."
            )

        scores = []

        for item in session.get(
            "questions",
            [],
        ):

            evaluation = item.get(
                "evaluation",
                {},
            )

            score = evaluation.get(
                "score"
            )

            if isinstance(
                score,
                (int, float),
            ):

                scores.append(score)

        average_score = 0

        if scores:

            average_score = round(
                sum(scores)
                / len(scores),
                2,
            )

        return {
            "session_id": (
                session.get(
                    "session_id"
                )
            ),

            "status": (
                session.get(
                    "status"
                )
            ),

            "target_role": (
                session.get(
                    "target_role"
                )
            ),

            "total_questions": (
                session.get(
                    "total_questions",
                    self.TOTAL_QUESTIONS,
                )
            ),

            "completed_questions": (
                len(
                    session.get(
                        "questions",
                        [],
                    )
                )
            ),

            "average_score": (
                average_score
            ),

            "questions": (
                session.get(
                    "questions",
                    [],
                )
            ),
        }

    # =====================================================
    # GET SESSION
    # =====================================================

    def get_session(
        self,
        session_id: str,
    ) -> dict:

        return (
            self.session_manager.get_session(
                session_id
            )
        )