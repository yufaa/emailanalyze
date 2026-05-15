import logging

from app.analysis.client import get_llm_client
from app.analysis.parser import LeadExtraction, parse_llm_response
from app.analysis.prompts import SYSTEM_PROMPT, build_user_prompt
from app.config import settings

logger = logging.getLogger(__name__)


async def analyze_email(subject: str, body: str) -> dict:
    client = get_llm_client()
    response = await client.chat.completions.create(
        model=settings.deepseek_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(subject, body)},
        ],
        temperature=0.1,
        response_format={"type": "json_object"},
    )

    raw = response.choices[0].message.content or "{}"
    try:
        result: LeadExtraction = parse_llm_response(raw)
    except Exception:
        logger.exception("Failed to parse LLM response: %s", raw)
        return {}

    return result.model_dump()
