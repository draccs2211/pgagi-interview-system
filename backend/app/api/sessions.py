import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.models.session import InterviewSession, SessionStatus
from app.models.schemas import SessionCreateResponse, RoleEnum, ExperienceLevelEnum
from app.services.resume_service import (
    extract_text_from_pdf,
    analyze_resume,
    save_resume_file,
)

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/create", response_model=SessionCreateResponse)
async def create_session(
    candidate_name: str = Form(...),
    candidate_email: str = Form(None),
    target_role: RoleEnum = Form(...),
    experience_level: ExperienceLevelEnum = Form(...),
    resume: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Create a new interview session with resume upload."""

    if not resume.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF resumes are accepted")

    file_content = await resume.read()
    if len(file_content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="Resume file too large (max 10MB)")

    session = InterviewSession(
        candidate_name=candidate_name,
        candidate_email=candidate_email,
        target_role=target_role.value,
        status=SessionStatus.CREATED,
    )
    db.add(session)
    await db.flush()

    try:
        file_path = await save_resume_file(file_content, resume.filename, session.id)
        resume_text = await extract_text_from_pdf(file_path)
        extracted_skills = await analyze_resume(resume_text, target_role.value)

        # User selected level override — don't rely on LLM guess
        extracted_skills.experience_level = experience_level.value

        session.resume_path = file_path
        session.resume_text = resume_text[:5000]
        session.extracted_skills = extracted_skills.model_dump()
        session.status = SessionStatus.ACTIVE

        await db.commit()

        # Total questions based on level
        from app.services.question_service import LEVEL_CONFIG
        total_q = LEVEL_CONFIG[experience_level.value]["total_questions"]

        logger.info(f"Created session {session.id} for {candidate_name} [{experience_level.value}]")
        return SessionCreateResponse(
            session_id=session.id,
            candidate_name=candidate_name,
            target_role=target_role.value,
            experience_level=experience_level.value,
            status=session.status.value,
            message=f"Session created. {total_q} questions prepared for {target_role.value} ({experience_level.value} level).",
        )

    except Exception as e:
        await db.rollback()
        logger.error(f"Session creation failed: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to process resume: {str(e)}")