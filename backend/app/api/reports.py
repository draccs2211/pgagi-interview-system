import logging
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.core.database import get_db
from app.models.session import InterviewSession, Question, SessionReport, SessionStatus
from app.models.schemas import ReportResponse, QAItem
from app.services.report_service import generate_session_report

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/{session_id}/generate", response_model=ReportResponse)
async def generate_report(session_id: str, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(InterviewSession)
        .where(InterviewSession.id == session_id)
        .options(
            selectinload(InterviewSession.questions).selectinload(Question.answer),
            selectinload(InterviewSession.report),
        )
    )
    session = result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    if session.status != SessionStatus.COMPLETED:
        raise HTTPException(status_code=400, detail="Interview not yet completed")

    # Already exists — return cached, no regeneration
    if session.report:
        return _build_report_response(session)

    # Build Q&A pairs
    qa_pairs = []
    for q in sorted(session.questions, key=lambda x: x.order_index):
        if q.answer:
            qa_pairs.append({
                "question": q.question_text,
                "answer": q.answer.answer_text,
                "question_type": q.question_type,
            })

    if not qa_pairs:
        raise HTTPException(status_code=400, detail="No Q&A pairs found in session")

    try:
        report_data = await generate_session_report(
            candidate_name=session.candidate_name,
            target_role=session.target_role,
            extracted_skills=session.extracted_skills or {},
            qa_pairs=qa_pairs,
        )
    except Exception as e:
        logger.error(f"Report generation failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate report")

    # Check one more time before insert (race condition guard)
    check = await db.execute(
        select(SessionReport).where(SessionReport.session_id == session_id)
    )
    existing = check.scalar_one_or_none()
    if existing:
        # Someone already inserted — reload and return
        result2 = await db.execute(
            select(InterviewSession)
            .where(InterviewSession.id == session_id)
            .options(
                selectinload(InterviewSession.questions).selectinload(Question.answer),
                selectinload(InterviewSession.report),
            )
        )
        session = result2.scalar_one()
        return _build_report_response(session)

    report = SessionReport(
        session_id=session_id,
        summary=report_data.get("summary", ""),
        topics_covered=report_data.get("topics_covered", []),
        strengths=report_data.get("strengths", []),
        areas_to_improve=report_data.get("areas_to_improve", []),
        overall_assessment=report_data.get("overall_assessment", ""),
    )
    db.add(report)
    await db.commit()

    result3 = await db.execute(
        select(InterviewSession)
        .where(InterviewSession.id == session_id)
        .options(
            selectinload(InterviewSession.questions).selectinload(Question.answer),
            selectinload(InterviewSession.report),
        )
    )
    session = result3.scalar_one()
    return _build_report_response(session)


def _build_report_response(session: InterviewSession) -> ReportResponse:
    report = session.report
    qa_transcript = []
    for q in sorted(session.questions, key=lambda x: x.order_index):
        if q.answer:
            qa_transcript.append(
                QAItem(
                    question=q.question_text,
                    answer=q.answer.answer_text,
                    question_type=q.question_type,
                    source_topics=q.source_topics,
                )
            )

    duration = None
    if session.completed_at and session.created_at:
        delta = session.completed_at - session.created_at
        duration = round(delta.total_seconds() / 60, 1)

    return ReportResponse(
        session_id=session.id,
        candidate_name=session.candidate_name,
        target_role=session.target_role,
        experience_level=(session.extracted_skills or {}).get("experience_level", "junior"),
        summary=report.summary,
        topics_covered=report.topics_covered,
        strengths=report.strengths,
        areas_to_improve=report.areas_to_improve,
        overall_assessment=report.overall_assessment,
        qa_transcript=qa_transcript,
        duration_minutes=duration,
        created_at=report.created_at,
    )