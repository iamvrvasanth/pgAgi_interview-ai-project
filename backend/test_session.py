import json

from app.interview.session_manager import (
    InterviewSessionManager,
)

from app.interview.result_generator import (
    InterviewResultGenerator,
)


# =====================================================
# Configuration
# =====================================================

TARGET_ROLE = "Machine Learning Engineer"

# Development/testing only.
# The real InterviewSessionManager remains 10 questions.
TOTAL_TEST_QUESTIONS = 2


def main():

    session_manager = InterviewSessionManager()

    # =====================================================
    # 1. Create session
    # =====================================================

    print("\n1. Creating interview session...")

    session = session_manager.create_session(
        target_role=TARGET_ROLE,
        candidate=None,
    )

    session_id = session["session_id"]

    print(
        f"   Session ID: {session_id}"
    )

    # =====================================================
    # 2-5. Simulate test questions
    # =====================================================

    for i in range(1, TOTAL_TEST_QUESTIONS + 1):

        print(
            f"\n========== QUESTION "
            f"{i}/{TOTAL_TEST_QUESTIONS} =========="
        )

        # -------------------------------------------------
        # Question
        # -------------------------------------------------

        question = {
            "question": (
                f"Test interview question {i}: "
                "How did you apply this technology "
                "in your project?"
            ),

            "topic": "Machine Learning",

            "skill": "Machine Learning",

            "difficulty": "medium",

            "question_type": "resume_project",
        }

        print(
            f"Question: "
            f"{question['question']}"
        )

        session_manager.save_question(
            session_id=session_id,
            question=question,
        )

        # -------------------------------------------------
        # Candidate answer
        # -------------------------------------------------

        answer = (
            f"I applied the technology in my project "
            f"and evaluated the implementation "
            f"for question {i}."
        )

        session_manager.save_answer(
            session_id=session_id,
            answer=answer,
        )

        print(
            f"Answer saved: {answer}"
        )

        # -------------------------------------------------
        # Evaluation
        # -------------------------------------------------

        evaluation = {
            "score": 7,

            "technical_correctness": "strong",

            "relevance": "strong",

            "depth": "moderate",

            "clarity": "strong",
        }

        session_manager.save_evaluation(
            session_id=session_id,
            evaluation=evaluation,
        )

        # -------------------------------------------------
        # Decision
        # -------------------------------------------------

        decision = {
            "decision": "continue",

            "reason": (
                "Continue to next main question."
            ),

            "next_action": "next_question",
        }

        session_manager.save_decision(
            session_id=session_id,
            decision=decision,
        )

        # -------------------------------------------------
        # Finish question
        # -------------------------------------------------

        session_manager.finish_question(
            session_id
        )

        print(
            f"Question {i} completed."
        )

        # remaining_questions() may not exist in
        # older versions, so calculate safely.

        remaining = (
            TOTAL_TEST_QUESTIONS - i
        )

        print(
            f"Remaining test questions: "
            f"{remaining}"
        )

    # =====================================================
    # 6. Complete interview
    # =====================================================

    print(
        "\n6. Completing interview session..."
    )

    # IMPORTANT:
    # The real session requires 10 questions.
    # force=True is used ONLY because this is
    # a 2-question development test.

    final_session = (
        session_manager.complete_session(
            session_id,
            force=True,
        )
    )

    # =====================================================
    # 7. Display final session
    # =====================================================

    print(
        "\n========== FINAL SESSION =========="
    )

    print(
        json.dumps(
            final_session,
            indent=2,
            ensure_ascii=False,
        )
    )

    print(
        "\n==================================="
    )

    print(
        f"Status: "
        f"{final_session['status']}"
    )

    print(
        f"Questions completed: "
        f"{len(final_session['questions'])}/"
        f"{TOTAL_TEST_QUESTIONS}"
    )

    # =====================================================
    # 8. Generate final interview report
    # =====================================================

    print(
        "\n7. Generating final interview report..."
    )

    result_generator = (
        InterviewResultGenerator()
    )

    report = result_generator.generate(
        final_session
    )

    # =====================================================
    # 9. Display final report
    # =====================================================

    print(
        "\n========== FINAL INTERVIEW REPORT =========="
    )

    print(
        json.dumps(
            report,
            indent=2,
            ensure_ascii=False,
        )
    )

    print(
        "\n============================================="
    )

    # =====================================================
    # 10. Summary
    # =====================================================

    print(
        "\n========== INTERVIEW SUMMARY =========="
    )

    print(
        f"Target Role: "
        f"{report['target_role']}"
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