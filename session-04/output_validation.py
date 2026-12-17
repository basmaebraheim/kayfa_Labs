
from typing import Literal

from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    """Structured and validated candidate profile extracted from a CV."""

    candidate_name: str = Field(
        description="Full name of the candidate. Use 'Not specified' if unavailable."
    )

    current_job_title: str = Field(
        description="Current or most recent professional job title."
    )

    candidate_age: float = Field(
        ge=25,
        le=40,
        description="Candidate's age in years. Must be between 25 and 40."
    )

    experience_years: float = Field(
        ge=1,
        le=7,
        description="Total professional experience in years. Must be between 1 and 7."
    )

    seniority_level: Literal["Junior", "Mid", "Senior"] = Field(
        description="Candidate's estimated seniority based on demonstrated experience and responsibilities."
    )

    technical_skills: list[str] = Field(
        description="List of technical skills, programming languages, frameworks, and tools explicitly mentioned in the CV."
    )

    education: list[str] = Field(
        description="List of educational qualifications and certifications mentioned in the CV."
    )

    key_strengths: list[str] = Field(
        description="List of the candidate's main professional strengths supported by CV evidence."
    )

    professional_summary: str = Field(
        min_length=20,
        description="A concise professional summary of the candidate in 2-3 sentences."
    )

    missing_information: list[str] = Field(
        description="Important candidate information that is missing or unclear in the CV."
    )
