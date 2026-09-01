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


PDF_PATH = "app/resume/candidate_resume.pdf"


def main():

    # =================================================
    # 1. Extract resume
    # =================================================

    print("1. Extracting resume...")

    resume_text = extract_resume_text(
        PDF_PATH
    )

    print(
        f"   Characters: {len(resume_text)}"
    )

    # =================================================
    # 2. Parse resume
    # =================================================

    print("\n2. Parsing resume...")

    parser = ResumeParser()

    candidate = parser.parse(
        resume_text=resume_text,
        target_role="AI/ML Engineer",
    )

    print(
        "   Candidate parsed successfully."
    )

    # =================================================
    # 3. Select question topic
    # =================================================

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
            ensure_ascii=False,
        )
    )

    # =================================================
    # 4. Retrieve RAG knowledge
    # =================================================

    print("\n4. Retrieving RAG knowledge...")

    retriever = InterviewRetriever()

    retrieval_result = retriever.retrieve(
        candidate=candidate,
        plan=plan,
        top_k=5,
    )

    print("\n========== RETRIEVED KNOWLEDGE ==========")

    for index, result in enumerate(
        retrieval_result.get(
            "results",
            [],
        ),
        start=1,
    ):

        print(
            f"\nRESULT {index}"
        )

        print("-" * 50)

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
            f"{result.get('distance')}"
        )

        print("\nText:")

        print(
            result.get(
                "text",
                "",
            )
        )

    # =================================================
    # 5. Build interview context
    # =================================================

    print(
        "\n5. Building interview context..."
    )

    builder = InterviewContextBuilder()

    context = builder.build(
        candidate=candidate,
        plan=plan,
        retrieval_result=retrieval_result,
    )

    # =================================================
    # 6. Display final context
    # =================================================

    print(
        "\n" + "=" * 60
    )

    print(
        "INTERVIEW CONTEXT BUILT SUCCESSFULLY"
    )

    print(
        "=" * 60
    )

    print(
        json.dumps(
            context,
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()