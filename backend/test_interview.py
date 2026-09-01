import json

from app.resume.parser import (
    extract_resume_text,
    ResumeParser,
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

from app.interview.session_manager import (
    InterviewSessionManager,
)

from app.interview.result_generator import (
    InterviewResultGenerator,
)


RESUME_PATH = "app/resume/candidate_resume.pdf"

TARGET_ROLE = "Machine Learning Engineer"

TOTAL_QUESTIONS = 10


def print_json(data):

    print(
        json.dumps(
            data,
            indent=2,
            ensure_ascii=False,
        )
    )


def main():

    # =====================================================
    # 1. Extract resume
    # =====================================================

    print("\n1. Extracting resume...")

    resume_text = extract_resume_text(
        RESUME_PATH
    )

    print(
        f"   Characters: {len(resume_text)}"
    )

    # =====================================================
    # 2. Parse resume
    # =====================================================

    print("\n2. Parsing resume...")

    parser = ResumeParser()

    candidate = parser.parse(
        resume_text,
        TARGET_ROLE,
    )

    print(
        "   Candidate parsed successfully."
    )

    # =====================================================
    # 3. Create interview session
    # =====================================================

    print("\n3. Creating interview session...")

    session_manager = InterviewSessionManager()

    session = session_manager.create_session(
        target_role=TARGET_ROLE,
        candidate=candidate,
    )

    session_id = session["session_id"]

    print(
        f"   Session ID: {session_id}"
    )

    # =====================================================
    # Initialize components
    # =====================================================

    planner = QuestionPlanner()

    retriever = InterviewRetriever()

    context_builder = InterviewContextBuilder()

    question_generator = (
        InterviewQuestionGenerator()
    )

    answer_evaluator = (
        InterviewAnswerEvaluator()
    )

    # =====================================================
    # 4-10. Main interview loop
    # =====================================================

    for question_number in range(
        1,
        TOTAL_QUESTIONS + 1,
    ):

        print(
            "\n"
            + "=" * 60
        )

        print(
            f"QUESTION {question_number}/{TOTAL_QUESTIONS}"
        )

        print(
            "=" * 60
        )

        # =================================================
        # Question planning
        # =================================================

        print(
            "\n4. Selecting question topic..."
        )

        plan = planner.select_first_question(
            candidate
        )

        print(
            f"   Topic: {plan.topic}"
        )

        print(
            f"   Skill: {plan.skill}"
        )

        # =================================================
        # RAG retrieval
        # =================================================

        print(
            "\n5. Retrieving technical knowledge..."
        )

        retrieval_result = retriever.retrieve(
            candidate=candidate,
            plan=plan,
            top_k=5,
        )

        print(
            f"   Retrieved: "
            f"{len(retrieval_result['results'])}"
        )

        # =================================================
        # Build interview context
        # =================================================

        print(
            "\n6. Building interview context..."
        )

        interview_context = (
            context_builder.build(
                candidate=candidate,
                plan=plan,
                retrieval_result=retrieval_result,
            )
        )

        print(
            "   Context built successfully."
        )

        # =================================================
        # Generate question
        # =================================================

        print(
            "\n7. Generating interview question..."
        )

        generated = (
            question_generator.generate(
                interview_context
            )
        )

        print(
            "\n========== QUESTION =========="
        )

        print_json(
            generated
        )

        question = generated.get(
            "question",
            ""
        )

        if not question:
            raise ValueError(
                "Question generator returned an empty question."
            )

        # =================================================
        # Save question
        # =================================================

        session_manager.save_question(
            session_id=session_id,
            question=generated,
        )

        # =================================================
        # Candidate answer
        # =================================================

        print(
            "\n========== CANDIDATE ANSWER =========="
        )

        answer = input(
            "\nEnter candidate answer:\n> "
        ).strip()

        if not answer:

            print(
                "\nAnswer cannot be empty."
            )

            # Remove the unsolved current question
            # from the session count.
            #
            # For the first version, simply stop the
            # interview instead of consuming another API call.

            raise ValueError(
                "Candidate answer cannot be empty."
            )

        session_manager.save_answer(
            session_id=session_id,
            answer=answer,
        )

        # =================================================
        # Evaluate answer
        # =================================================

        print(
            "\n8. Evaluating candidate answer..."
        )

        evaluation = (
            answer_evaluator.evaluate(
                interview_context=interview_context,
                question=question,
                answer=answer,
            )
        )

        print(
            "\n========== EVALUATION =========="
        )

        print_json(
            evaluation
        )

        session_manager.save_evaluation(
            session_id=session_id,
            evaluation=evaluation,
        )

        # =================================================
        # No follow-up
        # =================================================

        decision = {
            "decision": "continue"
            if question_number < TOTAL_QUESTIONS
            else "complete",

            "reason": (
                "Continue to next main question."
                if question_number < TOTAL_QUESTIONS
                else "All 10 questions completed."
            ),

            "next_action": (
                "next_question"
                if question_number < TOTAL_QUESTIONS
                else "complete_interview"
            ),
        }

        session_manager.save_decision(
            session_id=session_id,
            decision=decision,
        )

        # =================================================
        # Finish question
        # =================================================

        session_manager.finish_question(
            session_id
        )

        print(
            f"\nProgress: "
            f"{question_number}/{TOTAL_QUESTIONS}"
        )

        # =================================================
        # Stop after question 10
        # =================================================

        if question_number == TOTAL_QUESTIONS:

            print(
                "\nAll 10 questions completed."
            )

    # =====================================================
    # 11. Complete session
    # =====================================================

    print(
        "\n11. Completing interview session..."
    )

    final_session = (
        session_manager.complete_session(
            session_id
        )
    )

    print(
        "\n========== FINAL SESSION =========="
    )

    print_json(
        final_session
    )

    # =====================================================
    # 12. Generate final report
    # =====================================================

    print(
        "\n12. Generating final interview report..."
    )

    result_generator = (
        InterviewResultGenerator()
    )

    report = result_generator.generate(
        final_session
    )

    # =====================================================
    # 13. Display final report
    # =====================================================

    print(
        "\n========== FINAL INTERVIEW REPORT =========="
    )

    print_json(
        report
    )

    print(
        "\n============================================="
    )

    # =====================================================
    # 14. Summary
    # =====================================================

    print(
        "\n========== INTERVIEW SUMMARY =========="
    )

    print(
        f"Session ID: "
        f"{report['session_id']}"
    )

    print(
        f"Target Role: "
        f"{report['target_role']}"
    )

    print(
        f"Status: "
        f"{report['status']}"
    )

    print(
        f"Questions: "
        f"{report['completed_questions']}/"
        f"{report['total_questions']}"
    )

    print(
        f"Average Score: "
        f"{report['average_score']}/10"
    )

    print(
        f"Overall Assessment: "
        f"{report['overall_assessment']}"
    )

    print(
        f"Recommendation: "
        f"{report['recommendation']}"
    )

    print(
        "\n======================================="
    )


if __name__ == "__main__":
    main()