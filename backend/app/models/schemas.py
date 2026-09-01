from pydantic import BaseModel, Field
from typing import Optional


class Project(BaseModel):
    name: str
    description: Optional[str] = None

    technologies: list[str] = Field(
        default_factory=list
    )

    candidate_claims: list[str] = Field(
        default_factory=list
    )


class Experience(BaseModel):
    company: Optional[str] = None
    role: Optional[str] = None
    description: Optional[str] = None

    technologies: list[str] = Field(
        default_factory=list
    )


class Education(BaseModel):
    degree: Optional[str] = None
    institution: Optional[str] = None
    graduation_date: Optional[str] = None
    grade: Optional[str] = None


class CandidateProfile(BaseModel):
    name: Optional[str] = None
    target_role: str

    technical_skills: list[str] = Field(
        default_factory=list
    )

    professional_skills: list[str] = Field(
        default_factory=list
    )

    projects: list[Project] = Field(
        default_factory=list
    )

    experience: list[Experience] = Field(
        default_factory=list
    )

    education: list[Education] = Field(
        default_factory=list
    )

    certifications: list[str] = Field(
        default_factory=list
    )

    summary: Optional[str] = None
class QuestionPlan(BaseModel):
    topic: str
    skill: Optional[str] = None
    project: Optional[str] = None

    question_type: str
    difficulty: str     


class InterviewQuestion(BaseModel):
    question: str
    topic: str
    difficulty: str
    question_type: str

    source_pages: list[int] = Field(
        default_factory=list
    )


class InterviewAnswer(BaseModel):
    question_id: str
    question: str
    answer: str

    score: Optional[float] = None
    feedback: Optional[str] = None


class InterviewSession(BaseModel):
    session_id: str

    candidate: CandidateProfile

    role: str

    question_number: int = 0

    questions: list[InterviewQuestion] = Field(
        default_factory=list
    )

    answers: list[InterviewAnswer] = Field(
        default_factory=list
    )

    status: str = "active"
   