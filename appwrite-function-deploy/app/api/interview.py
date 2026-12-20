from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.interview.interview_service import (
    InterviewService,
)

from app.models.schemas import (
    CandidateProfile,
)


router = APIRouter(
    prefix="/interview",
    tags=["Interview"],
)


interview_service = InterviewService()


# =====================================================
# REQUEST MODELS
# =====================================================

class StartInterviewRequest(BaseModel):

    candidate: CandidateProfile

    target_role: str


class SubmitAnswerRequest(BaseModel):

    answer: str


# =====================================================
# START
# =====================================================

@router.post("/start")
def start_interview(
    request: StartInterviewRequest,
):

    try:

        return interview_service.start_interview(
            candidate=request.candidate,
            target_role=request.target_role,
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


# =====================================================
# SUBMIT ANSWER
# =====================================================

@router.post("/{session_id}/answer")
def submit_answer(
    session_id: str,
    request: SubmitAnswerRequest,
):

    try:

        return interview_service.submit_answer(
            session_id=session_id,
            answer=request.answer,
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


# =====================================================
# GET SESSION
# =====================================================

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