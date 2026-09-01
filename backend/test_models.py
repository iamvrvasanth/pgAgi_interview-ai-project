from app.models.schemas import (
    CandidateProfile,
    InterviewQuestion,
    InterviewAnswer,
    InterviewSession,
)


candidate = CandidateProfile(
    name="Test Candidate",
    target_role="AI/ML Engineer",
    skills=[
        "Python",
        "NLP",
        "Deep Learning",
    ],
    projects=[
        "Sentiment Analysis",
    ],
    summary="AI/ML student with NLP project experience.",
)


question = InterviewQuestion(
    question="What is supervised learning?",
    topic="machine learning",
    difficulty="easy",
    question_type="technical",
    source_pages=[7, 9],
)


answer = InterviewAnswer(
    question_id="q_001",
    question=question.question,
    answer="Supervised learning uses labeled training data.",
)


session = InterviewSession(
    session_id="session_001",
    candidate=candidate,
    role="AI/ML Engineer",
    question_number=1,
    questions=[question],
    answers=[answer],
)


print("Candidate:")
print(candidate.model_dump())

print("\nQuestion:")
print(question.model_dump())

print("\nAnswer:")
print(answer.model_dump())

print("\nSession:")
print(session.model_dump())