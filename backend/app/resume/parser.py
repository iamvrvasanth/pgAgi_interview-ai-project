from io import BytesIO

import pymupdf
from docx import Document

from app.llm.gemini import GeminiClient
from app.models.schemas import CandidateProfile


def extract_resume_text(pdf_path: str) -> str:
    """
    Extract text from a resume PDF.
    """

    document = pymupdf.open(pdf_path)

    pages = []

    for page in document:
        text = page.get_text()

        if text.strip():
            pages.append(text.strip())

    document.close()

    return "\n\n".join(pages)


def extract_resume_text_from_bytes(content: bytes, filename: str) -> str:
    """Extract text from a PDF or DOCX upload without persisting it."""
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if extension == "pdf":
      document = pymupdf.open(stream=content, filetype="pdf")
      pages = [page.get_text().strip() for page in document]
      document.close()
      return "\n\n".join(page for page in pages if page)

    if extension == "docx":
        document = Document(BytesIO(content))
        paragraphs = [paragraph.text.strip() for paragraph in document.paragraphs]
        table_text = [
            cell.text.strip()
            for table in document.tables
            for row in table.rows
            for cell in row.cells
            if cell.text.strip()
        ]
        return "\n".join(text for text in paragraphs + table_text if text)

    raise ValueError("Resume must be a PDF or DOCX file.")


class ResumeParser:

    def __init__(self):
        self.gemini = GeminiClient()

    def parse(
        self,
        resume_text: str,
        target_role: str,
    ) -> CandidateProfile:

        prompt = f"""
You are a resume information extraction system.

Extract structured information from the resume.

STRICT RULES:

1. Extract only information explicitly present
   in the resume.
2. Never invent companies, skills, projects,
   technologies, dates, grades, or achievements.
3. Preserve important numbers and measurable
   results exactly when possible.
4. Separate technical skills from professional/
   soft skills.
5. For projects, preserve important factual
   claims made by the candidate.
6. Do not independently verify claims.
7. candidate_claims means claims explicitly
   stated in the candidate's resume.
8. If information is missing, use null or [].
9. Return JSON only.
10. The target_role must be the role supplied
    by the application.

TARGET ROLE:
{target_role}

RESUME:
-------------------------
{resume_text}
-------------------------

Return exactly this JSON structure:

{{
  "name": null,
  "target_role": "{target_role}",

  "technical_skills": [],

  "professional_skills": [],

  "projects": [
    {{
      "name": "",
      "description": "",
      "technologies": [],
      "candidate_claims": []
    }}
  ],

  "experience": [
    {{
      "company": null,
      "role": null,
      "description": null,
      "technologies": []
    }}
  ],

  "education": [
    {{
      "degree": null,
      "institution": null,
      "graduation_date": null,
      "grade": null
    }}
  ],

  "certifications": [],

  "summary": null
}}
"""

        data = self.gemini.generate_json(prompt)

        return CandidateProfile.model_validate(data)