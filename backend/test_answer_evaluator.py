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

from app.interview.decision import (
    InterviewDecisionEngine,
)


RESUME_PATH = "app/resume/candidate_resume.pdf"

TARGET_ROLE = "Machine Learning Engineer"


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
    # 3. Select question topic
    # =====================================================

    print(
        "\n3. Selecting question topic..."
    )

    planner = QuestionPlanner()

    plan = planner.select_first_question(
        candidate
    )

    print(
        json.dumps(
            plan.model_dump(),
            indent=2,
            ensure_ascii=False,
        )
    )

    # =====================================================
    # 4. Retrieve RAG knowledge
    # =====================================================

    print(
        "\n4. Retrieving RAG knowledge..."
    )

    retriever = InterviewRetriever()

    retrieval_result = retriever.retrieve(
        candidate=candidate,
        plan=plan,
        top_k=5,
    )

    print(
        f"   Retrieved: "
        f"{len(retrieval_result.get('results', []))}"
    )

    # =====================================================
    # 5. Build interview context
    # =====================================================

    print(
        "\n5. Building interview context..."
    )

    context_builder = (
        InterviewContextBuilder()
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

    # =====================================================
    # 6. Generate interview question
    # =====================================================

    print(
        "\n6. Generating interview question..."
    )

    generator = (
        InterviewQuestionGenerator()
    )

    generated = generator.generate(
        interview_context
    )

    print(
        "\n========== QUESTION =========="
    )

    print(
        json.dumps(
            generated,
            indent=2,
            ensure_ascii=False,
        )
    )

    question = generated.get(
        "question",
        "",
    )

    # =====================================================
    # 7. Candidate answer
    # =====================================================

    print(
        "\n========== CANDIDATE ANSWER =========="
    )

    answer = input(
        "\nEnter candidate answer:\n> "
    )

    # =====================================================
    # 8. Evaluate candidate answer
    # =====================================================

    print(
        "\n8. Evaluating candidate answer..."
    )

    evaluator = (
        InterviewAnswerEvaluator()
    )

    evaluation = evaluator.evaluate(
        interview_context=interview_context,
        question=question,
        answer=answer,
    )

    print(
        "\n========== ANSWER EVALUATION =========="
    )

    print(
        json.dumps(
            evaluation,
            indent=2,
            ensure_ascii=False,
        )
    )

    # =====================================================
    # 9. Make interview decision
    # =====================================================

    print(
        "\n9. Making interview decision..."
    )

    decision_engine = (
        InterviewDecisionEngine()
    )

    decision = decision_engine.decide(
        interview_context=interview_context,
        question=question,
        answer=answer,
        evaluation=evaluation,
    )

    print(
        "\n========== INTERVIEW DECISION =========="
    )

    print(
        json.dumps(
            decision,
            indent=2,
            ensure_ascii=False,
        )
    )

    # =====================================================
    # 10. Generate follow-up if required
    # =====================================================

    if decision.get("decision") == "follow_up":

        print(
            "\n10. Generating follow-up question..."
        )

        follow_up = (
            generator.generate_follow_up(
                interview_context=interview_context,
                previous_question=generated,
                previous_answer=answer,
                evaluation=evaluation,
                decision=decision,
            )
        )

        print(
            "\n========== FOLLOW-UP QUESTION =========="
        )

        print(
            json.dumps(
                follow_up,
                indent=2,
                ensure_ascii=False,
            )
        )

    elif decision.get("decision") == "continue":

        print(
            "\n10. Candidate passed this question."
        )

        print(
            "    Ready for the next interview question."
        )

    else:

        print(
            "\n10. Interview topic completed."
        )

    # =====================================================
    # End
    # =====================================================

    print(
        "\n========================================"
    )


if __name__ == "__main__":
    main()