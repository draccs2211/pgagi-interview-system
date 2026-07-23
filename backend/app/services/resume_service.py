import os
import json
import logging
from pathlib import Path

import pdfplumber
from openai import AsyncOpenAI

from app.core.config import settings
from app.models.schemas import ExtractedSkills

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

EXTRACTION_SYSTEM_PROMPT = """You are a resume parser. Extract structured information from the resume text.
Return ONLY valid JSON with this exact structure:
{
  "skills": ["list of technical and soft skills"],
  "technologies": ["programming languages, frameworks, tools, libraries"],
  "domains": ["domain areas like ML, Web Dev, NLP, Computer Vision, etc."],
  "experience_level": "entry | mid | senior",
  "years_of_experience": "e.g. 1-2 years or Fresher"
}
Be thorough but accurate. Only include what is explicitly mentioned."""


async def extract_text_from_pdf(file_path: str) -> str:
    """Extract raw text from uploaded PDF resume."""
    try:
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
        return "\n".join(text_parts)
    except Exception as e:
        logger.error(f"PDF extraction failed: {e}")
        raise ValueError(f"Could not parse resume PDF: {str(e)}")


async def analyze_resume(resume_text: str, target_role: str) -> ExtractedSkills:
    """Use GPT-4o-mini to extract structured skills from resume text."""
    prompt = f"""
Target Role: {target_role}

Resume Text:
{resume_text[:3000]}

Extract the candidate's profile as JSON.
"""
    try:
        response = await client.chat.completions.create(
            model=settings.LLM_MODEL,
            messages=[
                {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=600,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content
        data = json.loads(raw)
        return ExtractedSkills(**data)
    except Exception as e:
        logger.error(f"Resume analysis failed: {e}")
        # Return basic fallback
        return ExtractedSkills(
            skills=["General programming"],
            technologies=[],
            domains=[],
            experience_level="entry",
        )


async def save_resume_file(file_content: bytes, filename: str, session_id: str) -> str:
    """Save uploaded resume to disk and return the path."""
    upload_dir = Path(settings.UPLOAD_DIR) / session_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    safe_filename = f"resume_{session_id}.pdf"
    file_path = upload_dir / safe_filename

    with open(file_path, "wb") as f:
        f.write(file_content)

    return str(file_path)
