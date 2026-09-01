from app.resume.parser import extract_resume_text
from app.resume.parser import ResumeParser
from app.interview.planner import QuestionPlanner


PDF_PATH = "app/resume/candidate_resume.pdf"


print("1. Extracting resume...")

resume_text = extract_resume_text(PDF_PATH)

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