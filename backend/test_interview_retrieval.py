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


PDF_PATH = "app/resume/candidate_resume.pdf"


def main():

    print("1. Extracting resume...")

    resume_text = extract_resume_text(
        PDF_PATH
    )

    print(
        f"   Characters: {len(resume_text)}"
    )

    print("\n2. Parsing resume...")

    parser = ResumeParser()

    candidate = parser.parse(
        resume_text=resume_text,
        target_role="AI/ML Engineer",
    )

    print("\n3. Selecting question topic...")

    planner = QuestionPlanner()

    plan = planner.select_first_question(
        candidate
    )

    print("\n========== QUESTION PLAN ==========")

    print(
        plan.model_dump_json(
            indent=2
        )
    )

    print("\n4. Retrieving RAG knowledge...")

    retriever = InterviewRetriever()

    retrieved = retriever.retrieve(
        candidate=candidate,
        plan=plan,
        top_k=5,
    )

    print(
        "\n========== RETRIEVAL QUERY =========="
    )

    print(
        retrieved["query"]
    )

    print(
        "\n========== RETRIEVED KNOWLEDGE =========="
    )

    for index, result in enumerate(
        retrieved["results"],
        start=1,
    ):

        print(
            f"\nRESULT {index}"
        )

        print("-" * 50)

        print(
            "Page:",
            result["metadata"]["page_number"]
        )

        print(
            "Chunk:",
            result["metadata"]["chunk_index"]
        )

        print(
            "Distance:",
            result["distance"]
        )

        print("\nText:")

        print(
            result["text"][:1000]
        )


if __name__ == "__main__":
    main()