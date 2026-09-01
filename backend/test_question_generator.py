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
    # 3. Select question plan
    # =====================================================

    print("\n3. Selecting question topic...")

    planner = QuestionPlanner()

    plan = planner.select_first_question(
        candidate
    )

    print("\n========== QUESTION PLAN ==========")

    print(
        json.dumps(
            plan.model_dump(),
            indent=2,
        )
    )

    # =====================================================
    # 4. Retrieve RAG knowledge
    # =====================================================

    print("\n4. Retrieving RAG knowledge...")

    retriever = InterviewRetriever()

    retrieval_result = retriever.retrieve(
        candidate=candidate,
        plan=plan,
        top_k=5,
    )

    print(
        "\n========== RETRIEVED KNOWLEDGE =========="
    )

    for index, result in enumerate(
        retrieval_result["results"],
        start=1,
    ):

        print(
            f"\nRESULT {index}"
        )

        print(
            "------------------------------------------"
        )

        print(
            f"Page: "
            f"{result['metadata'].get('page_number')}"
        )

        print(
            f"Chunk: "
            f"{result['metadata'].get('chunk_index')}"
        )

        print(
            f"Distance: "
            f"{result['distance']}"
        )

        print(
            f"\n{result['text'][:800]}"
        )

    # =====================================================
    # 5. Build interview context
    # =====================================================

    print("\n5. Building interview context...")

    context_builder = InterviewContextBuilder()

    interview_context = context_builder.build(
        candidate=candidate,
        plan=plan,
        retrieval_result=retrieval_result,
    )

    print(
        "   Context built successfully."
    )

    # =====================================================
    # 6. Generate interview question
    # =====================================================

    print("\n6. Generating interview question...")

    generator = InterviewQuestionGenerator()

    generated_question = generator.generate(
        interview_context
    )

    print(
        "\n========== GENERATED QUESTION =========="
    )

    print(
        json.dumps(
            generated_question,
            indent=2,
            ensure_ascii=False,
        )
    )

    print(
        "\n========================================"
    )

    print(
        "\nQuestion generation completed."
    )


if __name__ == "__main__":
    main()