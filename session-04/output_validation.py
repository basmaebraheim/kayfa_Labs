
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
        ge=0,
        le=40,
        description="Candidate's age in years. Must be between 0 and 40."
    )

    experience_years: float = Field(
        ge=0,
        le=7,
        description="Total professional experience in years. Must be between 0 and 7."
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


def to_markdown(output: CandidateProfile) -> str:
    """Render the complete candidate profile as a Markdown report."""

    lines = [
        "# Candidate Profile Report",
        "",
        "---",
        "",
        "## 1. Candidate Information",
        "",
        f"- **Full Name:** {output.candidate_name}",
        f"- **Age:** {output.candidate_age} years",
        f"- **Current / Most Recent Job Title:** {output.current_job_title}",
        f"- **Total Professional Experience:** {output.experience_years} years",
        f"- **Seniority Level:** {output.seniority_level}",
        "",
        "---",
        "",
        "## 2. Technical Skills",
        "",
    ]

    if output.technical_skills:
        lines.extend(f"- {skill}" for skill in output.technical_skills)
    else:
        lines.append("- No technical skills specified.")

    lines.extend([
        "",
        "---",
        "",
        "## 3. Education & Certifications",
        "",
    ])

    if output.education:
        lines.extend(f"- {item}" for item in output.education)
    else:
        lines.append("- No education or certifications specified.")

    lines.extend([
        "",
        "---",
        "",
        "## 4. Key Strengths",
        "",
    ])

    if output.key_strengths:
        lines.extend(f"- {strength}" for strength in output.key_strengths)
    else:
        lines.append("- No key strengths identified.")

    lines.extend([
        "",
        "---",
        "",
        "## 5. Professional Summary",
        "",
        output.professional_summary,
        "",
        "---",
        "",
        "## 6. Missing or Unclear Information",
        "",
    ])

    if output.missing_information:
        lines.extend(f"- {item}" for item in output.missing_information)
    else:
        lines.append("- No missing information identified.")

    lines.extend([
        "",
        "---",
        "",
        "## 7. Screening Conclusion",
        "",
        f"- **Candidate:** {output.candidate_name}",
        f"- **Seniority:** {output.seniority_level}",
        f"- **Experience:** {output.experience_years} years",
        f"- **Technical Skills Count:** {len(output.technical_skills)}",
        "",
        "> This report is based only on the information extracted from the CV. "
        "Final hiring decisions should be made by a human recruiter.",
        "",
    ])

    return "\n".join(lines)
