"""CandidateProfile schema and its Markdown report (Session 4, Task 4)."""
from typing import Literal

from pydantic import BaseModel, Field


class CandidateProfile(BaseModel):
    """Structured and validated candidate profile extracted from a CV."""

    candidate_name: str = Field(
        min_length=1,
        description="Full name of the candidate. Use 'Not specified' if the CV gives no name.",
    )

    current_job_title: str = Field(
        min_length=1,
        description="Current or most recent job title. Use 'Not specified' if unavailable.",
    )

    candidate_age: int | None = Field(
        default=None,
        ge=0,
        description="Age in whole years ONLY if the CV states it explicitly; otherwise null. Never estimate it.",
    )

    experience_years: float = Field(
        ge=0,
        le=60,
        description="Total professional experience in years, as stated or calculated from the CV dates. 0 for none.",
    )

    seniority_level: Literal["Junior", "Mid", "Senior"] = Field(
        description="Estimated seniority, based on demonstrated experience and responsibilities, not job title alone.",
    )

    technical_skills: list[str] = Field(
        description="Technical skills, programming languages, frameworks and tools explicitly mentioned in the CV, one per item.",
    )

    education: list[str] = Field(
        description="Educational qualifications and certifications mentioned in the CV, one per item.",
    )

    key_strengths: list[str] = Field(
        min_length=1,
        description="2-5 main professional strengths, each supported by evidence in the CV.",
    )

    professional_summary: str = Field(
        min_length=20,
        description="A neutral professional summary of the candidate in 2-3 sentences.",
    )

    missing_information: list[str] = Field(
        description="Important professional information that is missing or unclear in the CV, one per item.",
    )


def format_years(value: float) -> str:
    """Show 5.0 as '5' and 2.5 as '2.5'."""
    return f"{value:g}"


def bullet_list(items: list[str], empty_text: str) -> list[str]:
    """Render a list field as Markdown bullets, or one placeholder bullet if it is empty."""
    return [f"- {item}" for item in items] if items else [f"- {empty_text}"]


def to_markdown(output: CandidateProfile) -> str:
    """Render the complete candidate profile as a Markdown report."""
    age = f"{output.candidate_age} years" if output.candidate_age is not None else "Not specified"
    experience = format_years(output.experience_years)

    lines = [
        "# Candidate Profile Report",
        "",
        "## 1. Candidate Information",
        "",
        f"- **Full Name:** {output.candidate_name}",
        f"- **Age:** {age}",
        f"- **Current / Most Recent Job Title:** {output.current_job_title}",
        f"- **Total Professional Experience:** {experience} years",
        f"- **Seniority Level:** {output.seniority_level}",
        "",
        "## 2. Technical Skills",
        "",
        *bullet_list(output.technical_skills, "No technical skills specified."),
        "",
        "## 3. Education & Certifications",
        "",
        *bullet_list(output.education, "No education or certifications specified."),
        "",
        "## 4. Key Strengths",
        "",
        *bullet_list(output.key_strengths, "No key strengths identified."),
        "",
        "## 5. Professional Summary",
        "",
        output.professional_summary,
        "",
        "## 6. Missing or Unclear Information",
        "",
        *bullet_list(output.missing_information, "No missing information identified."),
        "",
        "## 7. Screening Conclusion",
        "",
        f"- **Candidate:** {output.candidate_name}",
        f"- **Seniority:** {output.seniority_level}",
        f"- **Experience:** {experience} years",
        f"- **Technical Skills Count:** {len(output.technical_skills)}",
        "",
        "> This report is based only on the information extracted from the CV. "
        "Final hiring decisions should be made by a human recruiter.",
        "",
    ]
    return "\n".join(lines)
