from app.resume.parser import extract_resume_text
from app.resume.parser import ResumeParser


PDF_PATH = "app/resume/candidate_resume.pdf"


print("1. Extracting resume text...")

resume_text = extract_resume_text(PDF_PATH)

print(
    f"   Characters extracted: "
    f"{len(resume_text)}"
)


print("\n2. Parsing resume with Gemini...")

parser = ResumeParser()

candidate = parser.parse(
    resume_text=resume_text,
    target_role="AI/ML Engineer",
)


print("\n========== CANDIDATE PROFILE ==========\n")

print(
    candidate.model_dump_json(
        indent=2
    )
)