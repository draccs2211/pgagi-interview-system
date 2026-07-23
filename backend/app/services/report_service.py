import json
import logging
from openai import AsyncOpenAI

from app.core.config import settings

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

LEVEL_EXPECTATIONS = {
    "intern": "entry-level candidate with theoretical knowledge but limited hands-on experience",
    "junior": "junior developer with 1-2 years of practical experience",
    "senior": "senior engineer with deep expertise, architectural thinking, and ability to discuss tradeoffs",
}

REPORT_SYSTEM_PROMPT = """You are a senior technical hiring manager evaluating a candidate's interview performance.
Analyze the interview transcript and provide structured, level-appropriate feedback.
The candidate applied for {experience_level} level — evaluate them against THAT standard specifically.
Return ONLY valid JSON with this structure:
{{
  "summary": "2-3 sentence overall summary mentioning their experience level and performance against that bar",
  "topics_covered": ["list of technical topics discussed"],
  "strengths": ["specific strengths observed from the answers — be concrete"],
  "areas_to_improve": ["specific areas where the candidate can improve — be concrete"],
  "overall_assessment": "A paragraph with honest, balanced assessment. Mention the experience level ({experience_level}) explicitly. Give a hiring recommendation."
}}
If strengths list is empty because candidate gave no answers, still return an empty list [].
Do NOT say 'entry-level' if the candidate selected senior level."""


async def generate_session_report(
    candidate_name: str,
    target_role: str,
    extracted_skills: dict,
    qa_pairs: list[dict],
) -> dict:
    """Generate comprehensive interview report using GPT-4o-mini."""

    transcript_parts = []
    for i, qa in enumerate(qa_pairs, 1):
        transcript_parts.append(
            f"Q{i} [{qa['question_type']}]: {qa['question']}\n"
            f"A{i}: {qa['answer']}\n"
        )
    transcript = "\n".join(transcript_parts)

    skills_summary = ", ".join(extracted_skills.get("skills", [])[:8])
    experience_level = extracted_skills.get("experience_level", "junior")
    level_expectation = LEVEL_EXPECTATIONS.get(experience_level, LEVEL_EXPECTATIONS["junior"])

    user_prompt = f"""
Candidate: {candidate_name}
Role Applied: {target_role}
Experience Level Selected: {experience_level.upper()}
Expected Standard: {level_expectation}
Declared Skills: {skills_summary}

Interview Transcript:
{transcript}

Evaluate their performance against the {experience_level} standard specifically.
A senior candidate who gives basic answers should be rated poorly.
A intern who gives basic answers may still pass if foundational knowledge is correct.
"""

    system = REPORT_SYSTEM_PROMPT.format(experience_level=experience_level)

    response = await client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
        max_tokens=1000,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content
    report_data = json.loads(raw)
    return report_data