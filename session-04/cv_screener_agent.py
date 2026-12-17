"""Weak Agent (weak prompt) & Hardened Agent (hardened prompt + guardrails): TechStore support (Session 3, Task 3).

Run:  python cv_screener_agent.py          
Every turn is logged to agent.log with personal data masked.
"""
import logging
import os
import sys

from output_validation import CandidateProfile

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")  # keep the console (and screenshots) clean

from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelAPIError, ModelHTTPError

from guardrails import check_input, mask_pii
from llm import model
from prompts import BLOCKED_REPLY, CV_Screener_RULES, wrap_customer_message

LOG_FILE = "agent.log"
logger = logging.getLogger("techstore")
logger.setLevel(logging.INFO)
logger.propagate = False  # keep httpx/pydantic-ai logs (and anything secret) out of our file
if not logger.handlers:
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(message)s", "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(handler)


def build_agent() -> Agent:
    """Create the agent for one prompt version."""

    return Agent(model,output_type=CandidateProfile, system_prompt=CV_Screener_RULES, name="cv_screener", retries=2)


def ask(agent: Agent, user_message: str, history: list):
    """One model call with friendly error handling. Returns the result, or None on failure."""
    try:
        return agent.run_sync(user_message, message_history=history)
    except ModelHTTPError as error:  # the API answered with an error code
        if error.status_code == 401:
            raise SystemExit("Error: API key rejected. Check GROQ_API_KEY in .env.")
        if error.status_code == 429:
            print("CV screener: Too many requests. Please wait a moment and try again.")
        else:
            print(f"CV screener: Service error {error.status_code}. Please try again.")
    except ModelAPIError:  # no answer at all: network down, wrong URL, timeout
        print("CV screener: I can't reach the AI service. Check your connection and try again.")
    return None


def log_turn(status: str, user_message: str, reply: str) -> None:
    """Write one turn to the log file, with PII masked and on a single line."""
    user_text = mask_pii(user_message).replace("\n", " ")
    reply_text = mask_pii(reply).replace("\n", " ")
    logger.info(f"{status} | user: {user_text} | reply: {reply_text}")


def run_turn(agent: Agent, user_message: str, history: list) -> tuple[str | None, list]:
    """Run one turn and return (reply, new_history); reply is None if the model call failed.
    The history is updated only if the turn succeeded (reply is not None)."""
    prompt = user_message 
    allowed, reason = check_input(user_message)
    if not allowed:  # blocked: no API call, and nothing is added to memory
        log_turn(f"BLOCKED ({reason})", user_message, BLOCKED_REPLY)
        return BLOCKED_REPLY, history
    prompt = wrap_customer_message(mask_pii(user_message))

    result = ask(agent, prompt, history)
    if result is None:  # failed turn is not saved, so history stays consistent
        log_turn("ERROR", user_message, "(no reply)")
        return None, history

    reply = result.output.strip()
    log_turn("OK", user_message, reply)
    return reply, result.all_messages()  # save the turn only when it succeeded


def show_history(history: list) -> None:
    """Print what the agent will 'remember' on the next turn."""
    print(f"--- {len(history)} messages in history ---")
    for message in history:
        print(f"{message.kind:<9} {[part.part_kind for part in message.parts]}")


 

def main() -> None:  
    agent = build_agent()  

    history = []  # memory lives OUTSIDE the loop so it survives between turns
    print(f"{agent.name}: Hi. I'm your CV Screener. please send me your CV and I will analyze it for you.")
    print("(Type 'exit' to quit or '/history' to peek at the memory.)")

    while True:
        try:
            user_message = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):  # Ctrl+C or end of input
            user_message = "exit"

        if not user_message:  # no API call on empty input
            print(f"{agent.name}: Please send your CV, or 'exit' to leave.")
            continue
        if user_message.lower() in {"exit", "quit"}:
            print(f"{agent.name}: Goodbye!.")
            break
        if user_message == "/history":
            show_history(history)
            continue

        reply, history = run_turn(agent, user_message, history)
        if reply is not None:
            print(f"{agent.name}: {reply}")


if __name__ == "__main__":
    main()
