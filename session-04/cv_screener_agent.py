"""CV screener: returns a validated CandidateProfile plus a Markdown report (Session 4, Task 4).

Domain: CV screener -> CandidateProfile. Recruiters compare many candidates, so they need the same
validated fields (experience, seniority, skills) for every CV that code can sort and filter, not free text.

Run:  python cv_screener_agent.py cv.txt     -> screen one CV from a file
      python cv_screener_agent.py            -> paste a CV, finish with a line containing only END
Each run writes candidate_profile.json and candidate_report.md, and logs to agent.log with personal data masked.
"""
import logging
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")  # keep the console (and screenshots) clean

from pydantic_ai import Agent, ModelRetry, RunContext
from pydantic_ai.exceptions import ModelAPIError, ModelHTTPError, UnexpectedModelBehavior

from guardrails import check_input, mask_pii
from llm import model
from output_validation import CandidateProfile, to_markdown
from prompts import BLOCKED_REPLY, CV_SCREENER_RULES, wrap_cv

LOG_FILE = "agent.log"
JSON_FILE = "candidate_profile.json"
REPORT_FILE = "candidate_report.md"
END_MARKER = "END"

logger = logging.getLogger("cv_screener")
logger.setLevel(logging.INFO)
logger.propagate = False  # keep httpx/pydantic-ai logs (and anything secret) out of our file
if not logger.handlers:
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(message)s", "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(handler)


# deps = the CV text the model saw, so the validator can check claims against it.
agent = Agent(
    model,
    output_type=CandidateProfile,
    deps_type=str,
    system_prompt=CV_SCREENER_RULES,
    name="cv_screener",
    retries=2,
)


def age_is_stated(age: int, cv_text: str) -> bool:
    """True if the CV states this age explicitly: 'Age: 30', 'aged 30', '30 years old', '30 y/o'."""
    patterns = [
        rf"\bage[ds]?\b\W{{0,3}}{age}\b",          # Age 30 / Age: 30 / aged 30
        rf"\b{age}[\s-]*(years?|yrs?)[\s-]*old\b",     # 30 years old / 30-year-old
        rf"\b{age}\s*y/?o\b",                       # 30 y/o, 30yo
    ]
    return any(re.search(pattern, cv_text, re.IGNORECASE) for pattern in patterns)


@agent.output_validator
def check_output(ctx: RunContext[str], output: CandidateProfile) -> CandidateProfile:
    """Business rules the schema alone cannot express; each failure is sent back to the model."""
    list_fields = {
        "technical_skills": output.technical_skills,
        "education": output.education,
        "key_strengths": output.key_strengths,
        "missing_information": output.missing_information,
    }
    for name, items in list_fields.items():
        if any(not item.strip() for item in items):
            raise ModelRetry(f"The {name} list contains an empty value. Remove empty entries.")

    skills = [skill.strip().lower() for skill in output.technical_skills]
    if len(skills) != len(set(skills)):
        raise ModelRetry("technical_skills contains duplicates. List each skill only once.")

    # Stops the model from guessing an age (seen in agent.log before this rule existed).
    if output.candidate_age is not None and not age_is_stated(output.candidate_age, ctx.deps):
        raise ModelRetry(
            f"candidate_age={output.candidate_age} is not stated in the CV. "
            "Set candidate_age to null unless the CV states the age explicitly."
        )

    if output.seniority_level == "Senior" and output.experience_years < 2:
        raise ModelRetry(
            "seniority_level 'Senior' is inconsistent with under 2 years of experience. "
            "Re-check experience_years against the CV, or lower the seniority level."
        )
    return output


def ask(cv_text: str):
    """One model call with friendly error handling. Returns the result, or None on failure."""
    try:
        return agent.run_sync(wrap_cv(cv_text), deps=cv_text)
    except ModelHTTPError as error:  # the API answered with an error code
        if error.status_code == 401:
            raise SystemExit("Error: API key rejected. Check GROQ_API_KEY in .env.")
        if error.status_code == 429:
            print("CV screener: Too many requests. Please wait a moment and try again.")
        else:
            print(f"CV screener: Service error {error.status_code}. Please try again.")
    except ModelAPIError:  # no answer at all: network down, wrong URL, timeout
        print("CV screener: I can't reach the AI service. Check your connection and try again.")
    except UnexpectedModelBehavior as error:  # retries used up: the output never passed validation
        print(f"CV screener: I couldn't produce a valid profile for this CV ({error}).")
    return None


def log_turn(status: str, cv_text: str, reply: str) -> None:
    """Write one screening to the log file, with PII masked and on a single line."""
    cv_line = mask_pii(cv_text).replace("\n", " ")
    reply_line = mask_pii(reply).replace("\n", " ")
    logger.info(f"{status} | cv: {cv_line} | reply: {reply_line}")


def screen_cv(cv_text: str) -> CandidateProfile | None:
    """Screen one CV, independently of any other CV. Returns the profile, or None if blocked or failed."""
    allowed, reason = check_input(cv_text)
    if not allowed:  # blocked: no API call
        log_turn(f"BLOCKED ({reason})", cv_text, BLOCKED_REPLY)
        print(f"CV screener: {BLOCKED_REPLY}")
        return None

    result = ask(mask_pii(cv_text))
    if result is None:
        log_turn("ERROR", cv_text, "(no reply)")
        return None

    profile = result.output
    log_turn("OK", cv_text, profile.model_dump_json())
    return profile


def save_outputs(profile: CandidateProfile) -> str:
    """Write the validated JSON and its Markdown report to disk; return the Markdown."""
    report = to_markdown(profile)
    Path(JSON_FILE).write_text(profile.model_dump_json(indent=2), encoding="utf-8")
    Path(REPORT_FILE).write_text(report, encoding="utf-8")
    return report


def read_pasted_cv() -> str | None:
    """Read a multi-line CV from the console until a line with only END. None means quit."""
    lines = []
    while True:
        try:
            line = input()
        except (KeyboardInterrupt, EOFError):
            return None
        if line.strip() == END_MARKER:
            return "\n".join(lines).strip()
        if not lines and line.strip().lower() in {"exit", "quit"}:
            return None
        lines.append(line)


def show_result(profile: CandidateProfile) -> None:
    """Print the validated JSON and the Markdown report, and save both."""
    report = save_outputs(profile)
    print(f"\nresult.output is a {type(profile).__name__}")
    print("\n=== Validated JSON ===")
    print(profile.model_dump_json(indent=2))
    print("\n=== Markdown report ===")
    print(report)
    print(f"(Saved {JSON_FILE} and {REPORT_FILE})")


def main() -> None:
    if len(sys.argv) > 1:  # one CV from a file
        profile = screen_cv(Path(sys.argv[1]).read_text(encoding="utf-8"))
        if profile is not None:
            show_result(profile)
        return

    print(f"{agent.name}: Hi, I'm your CV Screener. Paste a CV, then type {END_MARKER} on its own line.")
    print("(Type 'exit' to quit.)")
    while True:
        print("\nCV:")
        cv_text = read_pasted_cv()
        if cv_text is None:
            print(f"{agent.name}: Goodbye!")
            break
        if not cv_text:
            print(f"{agent.name}: That was empty. Please paste a CV.")
            continue
        profile = screen_cv(cv_text)
        if profile is not None:
            show_result(profile)


if __name__ == "__main__":
    main()
