import logging
import random
from openai import AsyncOpenAI

from app.core.config import settings
from app.services.rag_service import rag_service

logger = logging.getLogger(__name__)

client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

LEVEL_CONFIG = {
    "intern": {
        "total_questions": 4,
        "type_sequence": ["conceptual", "conceptual", "applied", "conceptual"],
        "difficulty": "basic and foundational — suitable for someone with theoretical knowledge but limited experience",
    },
    "junior": {
        "total_questions": 5,
        "type_sequence": ["conceptual", "applied", "applied", "problem-solving", "conceptual"],
        "difficulty": "intermediate — practical knowledge with 1-2 years of experience expected",
    },
    "senior": {
        "total_questions": 6,
        "type_sequence": ["applied", "system-design", "problem-solving", "tradeoffs", "applied", "system-design"],
        "difficulty": "advanced — architectural thinking, tradeoffs, and deep expertise expected",
    },
}

QUESTION_SYSTEM_PROMPT = """You are an expert technical interviewer for {role} positions.

Your task: Generate ONE interview question at {difficulty} level.

Rules:
- Ask ONE clear, specific question only
- Ground the question in the provided technical context
- Make it relevant to the candidate's actual background
- Test {question_type} understanding specifically
- IMPORTANT: Pick a specific sub-topic from the context, not the most obvious one
- IMPORTANT: Generate a UNIQUE question — vary the angle significantly from previous questions
- Return ONLY the question text, nothing else, no preamble"""


async def generate_question(
    role: str,
    extracted_skills: dict,
    retrieved_context: list[dict],
    previous_questions: list[str],
    question_index: int,
) -> tuple[str, str, list[str]]:
    """
    Generate a contextual interview question.
    Returns: (question_text, question_type, source_topics)
    """
    experience_level = extracted_skills.get("experience_level", "intern")
    config = LEVEL_CONFIG.get(experience_level, LEVEL_CONFIG["junior"])

    skills_summary = ", ".join(extracted_skills.get("skills", [])[:5])
    tech_summary = ", ".join(extracted_skills.get("technologies", [])[:5])
    domains_summary = ", ".join(extracted_skills.get("domains", [])[:3])

    context_text = "\n\n---\n\n".join(
        [f"[Source: {c['source']}]\n{c['text']}" for c in retrieved_context[:3]]
    )

    source_topics = list({c["source"] for c in retrieved_context})

    prev_questions_text = "\n".join([f"- {q}" for q in previous_questions[-3:]])

    question_type = config["type_sequence"][question_index % len(config["type_sequence"])]
    difficulty = config["difficulty"]

    user_prompt = f"""
Candidate Profile:
- Role: {role}
- Experience Level: {experience_level}
- Skills: {skills_summary}
- Technologies: {tech_summary}
- Domains: {domains_summary}

Retrieved Technical Context:
{context_text}

Previous Questions Asked (do NOT repeat these topics):
{prev_questions_text if prev_questions_text else "None yet"}

Question {question_index + 1} — Type: {question_type}

Generate one {question_type} question at {difficulty} level, grounded in the above context.
"""

    system = QUESTION_SYSTEM_PROMPT.format(
        role=role,
        difficulty=difficulty,
        question_type=question_type,
    )

    response = await client.chat.completions.create(
        model=settings.LLM_MODEL,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt},
        ],
        temperature=settings.TEMPERATURE,
        max_tokens=300,
    )

    question_text = response.choices[0].message.content.strip().strip('"').strip("'")
    return question_text, question_type, source_topics


async def build_question_from_context(
    role: str,
    extracted_skills: dict,
    previous_questions: list[str],
    previous_topics: list[str],
    question_index: int,
) -> tuple[str, str, str, list[str]]:
    """
    Full pipeline: build queries -> retrieve context -> generate question.
    Returns: (question_text, question_type, context_used, source_topics)
    """
    queries = rag_service.build_context_queries(
        extracted_skills=extracted_skills,
        role=role,
        previous_topics=previous_topics,
    )

    # Shuffle for variety across sessions
    random.shuffle(queries)
    query = queries[question_index % len(queries)] if queries else f"{role} fundamentals"

    # Vary n_results slightly for different context each time
    n_results = random.randint(4, 7)
    retrieved = await rag_service.retrieve_context(query=query, role=role, n_results=n_results)

    if not retrieved:
        retrieved = await rag_service.retrieve_context(query=query, role="")

    context_text = " ".join([c["text"][:200] for c in retrieved[:2]])

    question_text, question_type, source_topics = await generate_question(
        role=role,
        extracted_skills=extracted_skills,
        retrieved_context=retrieved,
        previous_questions=previous_questions,
        question_index=question_index,
    )

    return question_text, question_type, context_text, source_topics