import json
import re

from pydantic import BaseModel, Field


class LeadExtraction(BaseModel):
    investment_type: str | None = Field(default=None)
    city: str | None = Field(default=None)
    voivodeship: str | None = Field(default=None)
    investor_name: str | None = Field(default=None)
    contact_name: str | None = Field(default=None)
    contact_phone: str | None = Field(default=None)
    contact_email: str | None = Field(default=None)
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)


def parse_llm_response(raw: str) -> LeadExtraction:
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    data = json.loads(cleaned)
    return LeadExtraction(**data)
