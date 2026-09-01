from app.interview.decision import InterviewDecisionEngine


def main():

    engine = InterviewDecisionEngine()

    evaluations = [
        {"score": 2},
        {"score": 5},
        {"score": 8},
    ]

    for evaluation in evaluations:

        result = engine.decide(
            evaluation=evaluation,
            question_count=2,
            max_questions=5,
        )

        print("\nEvaluation:")
        print(evaluation)

        print("Decision:")
        print(result)


if __name__ == "__main__":
    main()