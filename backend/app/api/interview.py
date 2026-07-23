import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.session import InterviewSession, Question, Answer, SessionStatus
from app.models.schemas import (
    AnswerSubmitRequest,
    AnswerSubmitResponse,
    QuestionResponse,
    SessionStateResponse,
)
from app.services.question_service import build_question_from_context, LEVEL_CONFIG

logger = logging.getLogger(__name__)
router = APIRouter()


def get_total_questions(session: InterviewSession) -> int:
    experience_level = (session.extracted_skills or {}).get("experience_level", "junior")
    return LEVEL_CONFIG.get(experience_level, LEVEL_CONFIG["junior"])["total_questions"]


async def _get_active_session(session_id: str, db: AsyncSession) -> InterviewSession:
    result = await db.execute(
        select(InterviewSession)
        .where(InterviewSession.id == session_id)
        .options(selectinload(InterviewSession.questions).selectinload(Question.answer))
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.status == SessionStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Session already completed")
    return session


@router.get("/{session_id}/next-question", response_model=QuestionResponse)
async def get_next_question(session_id: str, db: AsyncSession = Depends(get_db)):
    session = await _get_active_session(session_id, db)

    TOTAL_QUESTIONS = get_total_questions(session)

    answered_questions = [q for q in session.questions if q.answer is not None]
    question_index = len(answered_questions)

    if question_index >= TOTAL_QUESTIONS:
        raise HTTPException(status_code=400, detail="All questions have been answered")

    # Return already-generated but unanswered question
    unanswered = [q for q in session.questions if q.answer is None]
    if unanswered:
        q = sorted(unanswered, key=lambda x: x.order_index)[0]
        return QuestionResponse(
            question_id=q.id,
            question_text=q.question_text,
            question_type=q.question_type,
            order_index=q.order_index,
            source_topics=q.source_topics,
        )

    # Generate new question
    previous_questions = [q.question_text for q in answered_questions]
    previous_topics = []
    for q in answered_questions:
        if q.source_topics:
            previous_topics.extend(q.source_topics)

    try:
        question_text, question_type, context_text, source_topics = (
            await build_question_from_context(
                role=session.target_role,
                extracted_skills=session.extracted_skills or {},
                previous_questions=previous_questions,
                previous_topics=previous_topics,
                question_index=question_index,
            )
        )
    except Exception as e:
        logger.error(f"Question generation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate question")

    new_question = Question(
        session_id=session_id,
        question_text=question_text,
        question_type=question_type,
        retrieved_context=context_text,
        source_topics=source_topics,
        order_index=question_index,
    )
    db.add(new_question)
    await db.commit()
    await db.refresh(new_question)

    return QuestionResponse(
        question_id=new_question.id,
        question_text=new_question.question_text,
        question_type=new_question.question_type,
        order_index=new_question.order_index,
        source_topics=new_question.source_topics,
    )


@router.post("/submit-answer", response_model=AnswerSubmitResponse)
async def submit_answer(
    payload: AnswerSubmitRequest,
    db: AsyncSession = Depends(get_db),
):
    session = await _get_active_session(payload.session_id, db)

    TOTAL_QUESTIONS = get_total_questions(session)

    question = next(
        (q for q in session.questions if q.id == payload.question_id), None
    )
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")
    if question.answer:
        raise HTTPException(status_code=400, detail="Question already answered")

    answer = Answer(question_id=question.id, answer_text=payload.answer_text)
    db.add(answer)

    answered_count = sum(1 for q in session.questions if q.answer is not None) + 1
    interview_complete = answered_count >= TOTAL_QUESTIONS

    if interview_complete:
        session.status = SessionStatus.COMPLETED
        session.completed_at = datetime.utcnow()

    await db.commit()

    return AnswerSubmitResponse(
        question_id=payload.question_id,
        received=True,
        interview_complete=interview_complete,
    )


@router.get("/{session_id}/state", response_model=SessionStateResponse)
async def get_session_state(session_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(InterviewSession)
        .where(InterviewSession.id == session_id)
        .options(selectinload(InterviewSession.questions).selectinload(Question.answer))
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    TOTAL_QUESTIONS = get_total_questions(session)
    answered = [q for q in session.questions if q.answer is not None]
    unanswered = [q for q in session.questions if q.answer is None]

    current_q = None
    if unanswered and session.status == SessionStatus.ACTIVE:
        q = sorted(unanswered, key=lambda x: x.order_index)[0]
        current_q = QuestionResponse(
            question_id=q.id,
            question_text=q.question_text,
            question_type=q.question_type,
            order_index=q.order_index,
            source_topics=q.source_topics,
        )

    return SessionStateResponse(
        session_id=session_id,
        status=session.status.value,
        candidate_name=session.candidate_name,
        target_role=session.target_role,
        experience_level=(session.extracted_skills or {}).get("experience_level", "junior"),
        current_question=current_q,
        questions_asked=len(answered),
        total_questions=TOTAL_QUESTIONS,
    )