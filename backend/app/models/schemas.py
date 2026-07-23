from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class RoleEnum(str, Enum):
    AI_ML_ENGINEER = "AI/ML Engineer"
    DATA_SCIENTIST = "Data Scientist"


class ExperienceLevelEnum(str, Enum):
    INTERN = "intern"
    JUNIOR = "junior"
    SENIOR = "senior"


# Session Schemas
class SessionCreateRequest(BaseModel):
    candidate_name: str = Field(..., min_length=2, max_length=200)
    candidate_email: Optional[str] = None
    target_role: RoleEnum
    experience_level: ExperienceLevelEnum = ExperienceLevelEnum.INTERN


class SessionCreateResponse(BaseModel):
    session_id: str
    candidate_name: str
    target_role: str
    experience_level: str
    status: str
    message: str


class ExtractedSkills(BaseModel):
    skills: list[str] = []
    technologies: list[str] = []
    domains: list[str] = []
    experience_level: str = "intern"
    years_of_experience: Optional[str] = None


# Interview Schemas
class AnswerSubmitRequest(BaseModel):
    session_id: str
    question_id: str
    answer_text: str = Field(..., min_length=1, max_length=5000)


class QuestionResponse(BaseModel):
    question_id: str
    question_text: str
    question_type: str
    order_index: int
    source_topics: Optional[list[str]] = None


class AnswerSubmitResponse(BaseModel):
    question_id: str
    received: bool
    next_question: Optional[QuestionResponse] = None
    interview_complete: bool = False


class SessionStateResponse(BaseModel):
    session_id: str
    status: str
    candidate_name: str
    target_role: str
    experience_level: str
    current_question: Optional[QuestionResponse] = None
    questions_asked: int
    total_questions: int


# Report Schemas
class QAItem(BaseModel):
    question: str
    answer: str
    question_type: str
    source_topics: Optional[list[str]] = None


class ReportResponse(BaseModel):
    session_id: str
    candidate_name: str
    target_role: str
    experience_level: str
    summary: str
    topics_covered: list[str]
    strengths: list[str]
    areas_to_improve: list[str]
    overall_assessment: str
    qa_transcript: list[QAItem]
    duration_minutes: Optional[float] = None
    created_at: datetime