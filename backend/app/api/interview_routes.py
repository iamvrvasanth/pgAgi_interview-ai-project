from fastapi import APIRouter, File, Form, HTTPException, Request, UploadFile
from pydantic import BaseModel

from app.interview.interview_service import InterviewService
from app.models.schemas import CandidateProfile
from app.resume.parser import ResumeParser, extract_resume_text_from_bytes


router = APIRouter(
    prefix="/interview",
    tags=["Interview"],
)

interview_service = InterviewService()
resume_parser = ResumeParser()
MAX_RESUME_BYTES = 10 * 1024 * 1024


# =========================================================
# Request models
# =========================================================

class StartInterviewRequest(BaseModel):
    candidate: CandidateProfile
    target_role: str


class SubmitAnswerRequest(BaseModel):
    answer: str


# =========================================================
# START INTERVIEW
# =========================================================

@router.post("/start")
async def start_interview(
    request: Request,
    candidate_name: str | None = Form(default=None),
    target_role: str | None = Form(default=None),
    resume: UploadFile | None = File(default=None),
):

    try:

        content_type = request.headers.get("content-type", "")

        if content_type.startswith("application/json"):
            body = StartInterviewRequest.model_validate(await request.json())
            return interview_service.start_interview(
                candidate=body.candidate,
                target_role=body.target_role,
            )

        if resume is None or not resume.filename:
            raise ValueError("A PDF or DOCX resume is required.")

        if not target_role or not target_role.strip():
            raise ValueError("Target role is required.")

        extension = resume.filename.rsplit(".", 1)[-1].lower()
        if extension not in {"pdf", "docx"}:
            raise ValueError("Resume must be a PDF or DOCX file.")

        content = resume.file.read(MAX_RESUME_BYTES + 1)
        if len(content) > MAX_RESUME_BYTES:
            raise ValueError("Resume file must be 10 MB or smaller.")

        resume_text = extract_resume_text_from_bytes(content, resume.filename)
        if not resume_text.strip():
            raise ValueError("The uploaded resume contains no readable text.")

        candidate = resume_parser.parse(
            resume_text=resume_text,
            target_role=target_role.strip(),
        )
        if candidate_name and candidate_name.strip():
            candidate.name = candidate_name.strip()

        return interview_service.start_interview(
            candidate=candidate,
            target_role=target_role.strip(),
        )

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e),
        )


# =========================================================
# SUBMIT ANSWER
# =========================================================

@router.post("/{session_id}/answer")
def submit_answer(
    session_id: str,
    request: SubmitAnswerRequest,
):

    try:

        result = interview_service.submit_answer(
            session_id=session_id,
            answer=request.answer,
        )

        return result

    except ValueError as e:

        raise HTTPException(
            status_code=400,
            detail=str(e),
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e),
        )


# =========================================================
# GET SESSION
# =========================================================

@router.get("/{session_id}")
def get_interview(
    session_id: str,
):

    try:

        return interview_service.get_session(
            session_id
        )

    except ValueError as e:

        raise HTTPException(
            status_code=404,
            detail=str(e),
        )

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e),
        )