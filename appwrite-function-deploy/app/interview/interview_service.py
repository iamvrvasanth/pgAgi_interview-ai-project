from typing import Any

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


class InterviewService:

    TOTAL_QUESTIONS = 10

    # =====================================================
    # INIT
    # =====================================================

    def __init__(self):

        self.session_manager = (
            InterviewSessionManager()
        )

        self.planner = QuestionPlanner()

        self.retriever = InterviewRetriever()

        self.context_builder = (
            InterviewContextBuilder()
        )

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
    # START INTERVIEW
    # =====================================================

    def start_interview(
        self,
        candidate: Any,
        target_role: str,
    ) -> dict:

        # -------------------------------------------------
        # Create new session
        # -------------------------------------------------

        session = (
            self.session_manager.create_session(
                target_role=target_role,
                candidate=candidate,
            )
        )

        session_id = session["session_id"]

        # -------------------------------------------------
        # Q1
        # -------------------------------------------------

        question_number = 1

        # -------------------------------------------------
        # Planner selects Q1
        # -------------------------------------------------

        plan = (
            self.planner.select_first_question(
                candidate=candidate,
            )
        )

        # -------------------------------------------------
        # Retrieve knowledge
        # -------------------------------------------------

        retrieval_result = (
            self.retriever.retrieve(
                candidate=candidate,
                plan=plan,
                top_k=5,
            )
        )

        # -------------------------------------------------
        # Build context
        # -------------------------------------------------

        context = (
            self.context_builder.build(
                candidate=candidate,
                plan=plan,
                retrieval_result=retrieval_result,
            )
        )

        # -------------------------------------------------
        # Interview metadata
        # -------------------------------------------------

        context["question_number"] = question_number

        context["total_questions"] = (
            self.TOTAL_QUESTIONS
        )

        context["previous_questions"] = []

        context["previous_evaluations"] = []

        # -------------------------------------------------
        # Generate Q1
        # -------------------------------------------------

        generated = (
            self.question_generator.generate(
                context
            )
        )

        # -------------------------------------------------
        # FORCE MAIN QUESTION
        #
        # The question generator/evaluator may internally
        # know about follow-ups, but the SERVICE never
        # starts with or creates a follow-up question.
        # -------------------------------------------------

        if isinstance(generated, dict):

            generated["question_type"] = (
                "resume_project"
            )

        # -------------------------------------------------
        # Save Q1
        # -------------------------------------------------

        self.session_manager.save_question(
            session_id=session_id,
            question=generated,
        )

        # -------------------------------------------------
        # Response
        # -------------------------------------------------

        return {
            "session_id": session_id,
            "question_number": 1,
            "total_questions": self.TOTAL_QUESTIONS,
            "question": generated,
        }

    # =====================================================
    # SUBMIT ANSWER
    # =====================================================

    def submit_answer(
        self,
        session_id: str,
        answer: str,
    ) -> dict:

        # -------------------------------------------------
        # Get current session
        # -------------------------------------------------

        session = (
            self.session_manager.get_session(
                session_id
            )
        )

        # -------------------------------------------------
        # IMPORTANT:
        #
        # If the frontend accidentally sends another
        # answer after Q10, don't run evaluator again.
        # Return completed status instead of crashing.
        # -------------------------------------------------

        if session["status"] != "active":

            return {
                "status": "completed",
                "session_id": session_id,
                "question_number": min(
                    session.get(
                        "question_count",
                        self.TOTAL_QUESTIONS,
                    ),
                    self.TOTAL_QUESTIONS,
                ),
                "total_questions": (
                    self.TOTAL_QUESTIONS
                ),
                "message": (
                    "Interview has already completed."
                ),
            }

        # -------------------------------------------------
        # Validate answer
        # -------------------------------------------------

        if answer is None:

            raise ValueError(
                "Candidate answer cannot be empty."
            )

        answer = answer.strip()

        if not answer:

            raise ValueError(
                "Candidate answer cannot be empty."
            )

        # -------------------------------------------------
        # Current question
        # -------------------------------------------------

        current_question = (
            session.get(
                "current_question"
            )
        )

        if current_question is None:

            raise ValueError(
                "No active interview question."
            )

        question_text = (
            current_question.get(
                "question",
                "",
            )
        )

        # -------------------------------------------------
        # Determine current question number
        # -------------------------------------------------

        current_question_number = (
            self._get_current_question_number(
                session
            )
        )

        # -------------------------------------------------
        # Save answer
        # -------------------------------------------------

        self.session_manager.save_answer(
            session_id=session_id,
            answer=answer,
        )

        # -------------------------------------------------
        # Build evaluation context
        # -------------------------------------------------

        evaluation_context = (
            self._build_current_context(
                session=session,
            )
        )

        # -------------------------------------------------
        # Evaluate answer
        #
        # ONE evaluator call.
        #
        # If evaluator returns:
        #
        # follow_up_question
        #
        # WE IGNORE IT.
        #
        # The interview only uses the 10 planned
        # MAIN questions.
        # -------------------------------------------------

        evaluation = (
            self.answer_evaluator.evaluate(
                interview_context=evaluation_context,
                question=question_text,
                answer=answer,
            )
        )

        # -------------------------------------------------
        # Save evaluation
        # -------------------------------------------------

        self.session_manager.save_evaluation(
            session_id=session_id,
            evaluation=evaluation,
        )

        # =================================================
        # Q10 COMPLETION
        # =================================================

        if (
            current_question_number
            >= self.TOTAL_QUESTIONS
        ):

            # -------------------------------------------------
            # Decision
            # -------------------------------------------------

            decision = {
                "decision": "complete",
                "reason": (
                    "All 10 main interview questions "
                    "have been completed. Follow-up "
                    "questions are disabled."
                ),
                "next_action": "complete_interview",
            }

            self.session_manager.save_decision(
                session_id=session_id,
                decision=decision,
            )

            # -------------------------------------------------
            # Finish Q10
            # -------------------------------------------------

            self.session_manager.finish_question(
                session_id
            )

            # -------------------------------------------------
            # Get latest session
            # -------------------------------------------------

            final_session = (
                self.session_manager.get_session(
                    session_id
                )
            )

            # -------------------------------------------------
            # Complete session
            # -------------------------------------------------

            if (
                final_session["status"]
                != "completed"
            ):

                final_session = (
                    self.session_manager.complete_session(
                        session_id
                    )
                )

            # -------------------------------------------------
            # Generate final report
            # -------------------------------------------------

            report = (
                self.result_generator.generate(
                    final_session
                )
            )

            final_session["report"] = report

            # -------------------------------------------------
            # Final response
            # -------------------------------------------------

            return {
                "status": "completed",
                "session_id": session_id,
                "question_number": (
                    self.TOTAL_QUESTIONS
                ),
                "total_questions": (
                    self.TOTAL_QUESTIONS
                ),
                "evaluation": evaluation,
                "decision": decision,
                "report": report,
            }

        # =================================================
        # CONTINUE TO NEXT MAIN QUESTION
        # =================================================

        decision = {
            "decision": "continue",
            "reason": (
                "Proceed to the next main interview "
                "question. Follow-up questions are disabled."
            ),
            "next_action": "next_question",
        }

        self.session_manager.save_decision(
            session_id=session_id,
            decision=decision,
        )

        # -------------------------------------------------
        # Finish current question
        # -------------------------------------------------

        self.session_manager.finish_question(
            session_id
        )

        # -------------------------------------------------
        # Refresh session AFTER finishing current Q
        # -------------------------------------------------

        updated_session = (
            self.session_manager.get_session(
                session_id
            )
        )

        # -------------------------------------------------
        # Calculate EXACT next question number
        #
        # Q1 -> Q2
        # Q2 -> Q3
        # ...
        # Q9 -> Q10
        # -------------------------------------------------

        next_question_number = (
            current_question_number + 1
        )

        if (
            next_question_number
            > self.TOTAL_QUESTIONS
        ):

            raise ValueError(
                "Cannot generate more than 10 "
                "interview questions."
            )

        # -------------------------------------------------
        # Generate next MAIN question
        # -------------------------------------------------

        next_question = (
            self._generate_next_question(
                session=updated_session,
                question_number=(
                    next_question_number
                ),
            )
        )

        # -------------------------------------------------
        # Save next question
        # -------------------------------------------------

        self.session_manager.save_question(
            session_id=session_id,
            question=next_question,
        )

        # -------------------------------------------------
        # Response
        # -------------------------------------------------

        return {
            "status": "active",
            "session_id": session_id,
            "question_number": (
                next_question_number
            ),
            "total_questions": (
                self.TOTAL_QUESTIONS
            ),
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
        question_number: int,
    ) -> dict:

        # -------------------------------------------------
        # Safety check
        # -------------------------------------------------

        if (
            question_number < 1
            or question_number
            > self.TOTAL_QUESTIONS
        ):

            raise ValueError(
                f"Invalid interview question number: "
                f"{question_number}"
            )

        # -------------------------------------------------
        # Candidate
        # -------------------------------------------------

        candidate = session.get(
            "candidate"
        )

        target_role = session.get(
            "target_role"
        )

        # -------------------------------------------------
        # Previous questions
        # -------------------------------------------------

        previous_questions = (
            session.get(
                "questions",
                [],
            )
        )

        # -------------------------------------------------
        # Previous evaluations
        # -------------------------------------------------

        previous_evaluations = []

        for item in previous_questions:

            if not isinstance(
                item,
                dict,
            ):
                continue

            evaluation = item.get(
                "evaluation"
            )

            if evaluation:

                previous_evaluations.append(
                    evaluation
                )

        # -------------------------------------------------
        # ASK PLANNER FOR EXACT QUESTION NUMBER
        #
        # THIS IS THE IMPORTANT FIX.
        #
        # Never call:
        #
        #     planner.select_question(candidate)
        #
        # because the planner needs question_number.
        #
        # -------------------------------------------------

        plan = (
            self.planner.select_next_question(
                candidate=candidate,
                target_role=target_role,
                session=session,
                question_number=(
                    question_number
                ),
                previous_questions=(
                    previous_questions
                ),
                previous_evaluations=(
                    previous_evaluations
                ),
            )
        )

        # -------------------------------------------------
        # Retrieval
        # -------------------------------------------------

        retrieval_result = (
            self.retriever.retrieve(
                candidate=candidate,
                plan=plan,
                top_k=5,
            )
        )

        # -------------------------------------------------
        # Build context
        # -------------------------------------------------

        context = (
            self.context_builder.build(
                candidate=candidate,
                plan=plan,
                retrieval_result=(
                    retrieval_result
                ),
            )
        )

        # -------------------------------------------------
        # Add interview state
        # -------------------------------------------------

        context["question_number"] = (
            question_number
        )

        context["total_questions"] = (
            self.TOTAL_QUESTIONS
        )

        context["previous_questions"] = (
            previous_questions
        )

        context["previous_evaluations"] = (
            previous_evaluations
        )

        context["target_role"] = (
            target_role
        )

        # -------------------------------------------------
        # Generate MAIN question
        # -------------------------------------------------

        generated = (
            self.question_generator.generate(
                context
            )
        )

        # -------------------------------------------------
        # Force question type
        #
        # Even if generator accidentally returns
        # "follow_up", this question is a MAIN question
        # because the planner selected it by number.
        # -------------------------------------------------

        if isinstance(
            generated,
            dict,
        ):

            generated["question_type"] = (
                "resume_project"
            )

            # Make sure planner metadata is preserved
            # if generator omitted any field.

            generated.setdefault(
                "topic",
                plan.topic,
            )

            generated.setdefault(
                "skill",
                plan.skill,
            )

            generated.setdefault(
                "project",
                plan.project,
            )

            generated.setdefault(
                "difficulty",
                plan.difficulty,
            )

        return generated

    # =====================================================
    # CURRENT QUESTION NUMBER
    # =====================================================

    def _get_current_question_number(
        self,
        session: dict,
    ) -> int:

        # -------------------------------------------------
        # Prefer current_question metadata
        # -------------------------------------------------

        current_question = (
            session.get(
                "current_question",
                {},
            )
        )

        if isinstance(
            current_question,
            dict,
        ):

            number = (
                current_question.get(
                    "question_number"
                )
            )

            if isinstance(
                number,
                int,
            ):

                return number

        # -------------------------------------------------
        # Session question count
        # -------------------------------------------------

        count = (
            session.get(
                "question_count"
            )
        )

        if isinstance(
            count,
            int,
        ) and count > 0:

            return count

        # -------------------------------------------------
        # Fallback
        # -------------------------------------------------

        questions = (
            session.get(
                "questions",
                [],
            )
        )

        if questions:

            return len(questions)

        return 1

    # =====================================================
    # CURRENT EVALUATION CONTEXT
    # =====================================================

    def _build_current_context(
        self,
        session: dict,
    ) -> dict:

        current_question = (
            session.get(
                "current_question",
                {},
            )
        )

        if not isinstance(
            current_question,
            dict,
        ):

            current_question = {}

        # -------------------------------------------------
        # Previous interview records
        # -------------------------------------------------

        previous_questions = (
            session.get(
                "questions",
                [],
            )
        )

        previous_evaluations = []

        for item in previous_questions:

            if not isinstance(
                item,
                dict,
            ):
                continue

            evaluation = item.get(
                "evaluation"
            )

            if evaluation:

                previous_evaluations.append(
                    evaluation
                )

        # -------------------------------------------------
        # Context
        # -------------------------------------------------

        return {
            "candidate": session.get(
                "candidate"
            ),

            "target_role": session.get(
                "target_role"
            ),

            "question_number": (
                self._get_current_question_number(
                    session
                )
            ),

            "total_questions": (
                self.TOTAL_QUESTIONS
            ),

            "question_plan": {
                "topic": current_question.get(
                    "topic"
                ),

                "skill": current_question.get(
                    "skill"
                ),

                "difficulty": current_question.get(
                    "difficulty"
                ),

                "question_type": current_question.get(
                    "question_type"
                ),

                "project": current_question.get(
                    "project"
                ),
            },

            "project": {
                "candidate_claims": []
            },

            "retrieved_knowledge": [],

            "previous_questions": (
                previous_questions
            ),

            "previous_evaluations": (
                previous_evaluations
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

        completed = len(
            session.get(
                "questions",
                [],
            )
        )

        total = (
            session.get(
                "total_questions",
                self.TOTAL_QUESTIONS,
            )
        )

        completed = min(
            completed,
            total,
        )

        remaining = max(
            0,
            total - completed,
        )

        progress = (
            int(
                (completed / total) * 100
            )
            if total
            else 0
        )

        return {
            "session_id": session_id,
            "completed_questions": completed,
            "total_questions": total,
            "remaining_questions": remaining,
            "status": session.get(
                "status"
            ),
            "progress_percent": progress,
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

        completed = len(
            session.get(
                "questions",
                [],
            )
        )

        total = (
            session.get(
                "total_questions",
                self.TOTAL_QUESTIONS,
            )
        )

        if completed < total:

            raise ValueError(
                f"Interview requires {total} "
                f"completed questions. "
                f"Only {completed} completed."
            )

        if session["status"] != "completed":

            session = (
                self.session_manager.complete_session(
                    session_id
                )
            )

        return session

    # =====================================================
    # FINAL RESULT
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

        if (
            session["status"]
            != "completed"
        ):

            raise ValueError(
                "Interview has not been completed."
            )

        scores = []

        for item in session.get(
            "questions",
            [],
        ):

            if not isinstance(
                item,
                dict,
            ):
                continue

            evaluation = item.get(
                "evaluation",
                {},
            )

            if not isinstance(
                evaluation,
                dict,
            ):
                continue

            score = evaluation.get(
                "score"
            )

            try:

                scores.append(
                    float(score)
                )

            except (
                TypeError,
                ValueError,
            ):

                pass

        average_score = (
            round(
                sum(scores) / len(scores),
                2,
            )
            if scores
            else 0
        )

        return {
            "session_id": session[
                "session_id"
            ],

            "status": session[
                "status"
            ],

            "target_role": session[
                "target_role"
            ],

            "total_questions": session[
                "total_questions"
            ],

            "completed_questions": len(
                session.get(
                    "questions",
                    [],
                )
            ),

            "average_score": average_score,

            "questions": session.get(
                "questions",
                [],
            ),
        }