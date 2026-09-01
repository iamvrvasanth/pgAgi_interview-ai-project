from app.interview.controller import (
    InterviewController,
)


TARGET_ROLE = "Machine Learning Engineer"


def main():

    controller = InterviewController()

    print("\n1. Creating interview...")

    session = controller.create_interview(
        target_role=TARGET_ROLE
    )

    session_id = session["session_id"]

    print(
        f"Session ID: {session_id}"
    )

    # =====================================================
    # Simulate 10 questions
    # =====================================================

    for i in range(1, 11):

        print(
            f"\n========== QUESTION {i}/10 =========="
        )

        question = {
            "question": (
                f"How did you apply "
                f"machine learning in project {i}?"
            ),
            "topic": "Machine Learning",
            "skill": "Machine Learning",
            "difficulty": "medium",
            "question_type": "resume_project",
        }

        controller.session_manager.save_question(
            session_id,
            question,
        )

        answer = (
            "I applied machine learning "
            "using my project data and evaluated "
            "the model using validation results."
        )

        controller.session_manager.save_answer(
            session_id,
            answer,
        )

        evaluation = {
            "score": 7,
            "technical_correctness": "strong",
            "relevance": "strong",
            "depth": "moderate",
            "clarity": "strong",
        }

        controller.session_manager.save_evaluation(
            session_id,
            evaluation,
        )

        controller.session_manager.save_decision(
            session_id,
            {
                "decision": "continue",
                "reason": "Proceed to next question.",
                "next_action": "next_question",
            },
        )

        controller.session_manager.finish_question(
            session_id
        )

        progress = controller.get_progress(
            session_id
        )

        print(
            f"Progress: "
            f"{progress['completed_questions']}/"
            f"{progress['total_questions']}"
        )

    # =====================================================
    # Complete
    # =====================================================

    print(
        "\n6. Completing interview..."
    )

    final_session = (
        controller.complete_interview(
            session_id
        )
    )

    print(
        "\n========== FINAL SESSION =========="
    )

    print(
        f"Status: {final_session['status']}"
    )

    print(
        f"Questions: "
        f"{len(final_session['questions'])}/"
        f"{final_session['total_questions']}"
    )


if __name__ == "__main__":
    main()