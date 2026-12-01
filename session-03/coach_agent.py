"""Weak Agent (weak prompt) & Hardened Agent (hardened prompt + guardrails): TechStore support (Session 3, Task 3).

Run:  python coach_agent.py              -> asks which agent you want
      python coach_agent.py hardened     -> starts Hardened Agent directly
Every turn is logged to agent.log with personal data masked.
"""
import logging
import os
import sys

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")  # keep the console (and screenshots) clean

from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelAPIError, ModelHTTPError

from guardrails import check_input, mask_pii
from llm import model
from prompts import BLOCKED_REPLY, COACHES, wrap_customer_message

LOG_FILE = "agent.log"
logger = logging.getLogger("techstore")
logger.setLevel(logging.INFO)
logger.propagate = False  # keep httpx/pydantic-ai logs (and anything secret) out of our file
if not logger.handlers:
    handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s | %(message)s", "%Y-%m-%d %H:%M:%S"))
    logger.addHandler(handler)


def build_agent(coach: str) -> Agent:
    """Create the agent for one prompt version."""
    _, system_prompt = COACHES[coach]
    return Agent(model, system_prompt=system_prompt, name=coach)


def ask(agent: Agent, user_message: str, history: list):
    """One model call with friendly error handling. Returns the result, or None on failure."""
    try:
        return agent.run_sync(user_message, message_history=history)
    except ModelHTTPError as error:  # the API answered with an error code
        if error.status_code == 401:
            raise SystemExit("Error: API key rejected. Check GROQ_API_KEY in .env.")
        if error.status_code == 429:
            print("Agent: Too many requests. Please wait a moment and try again.")
        else:
            print(f"Agent: Service error {error.status_code}. Please try again.")
    except ModelAPIError:  # no answer at all: network down, wrong URL, timeout
        print("Agent: I can't reach the AI service. Check your connection and try again.")
    return None


def log_turn(coach: str, status: str, user_message: str, reply: str) -> None:
    """Write one turn to the log file, with PII masked and on a single line."""
    user_text = mask_pii(user_message).replace("\n", " ")
    reply_text = mask_pii(reply).replace("\n", " ")
    logger.info(f"{coach} | {status} | user: {user_text} | reply: {reply_text}")


def run_turn(coach: str, agent: Agent, user_message: str, history: list) -> tuple[str | None, list]:
    """Run one turn and return (reply, new_history); reply is None if the model call failed.

    Weak Agent: the raw message goes straight to the model (the BEFORE version).
    Hardened Agent: guardrail check -> mask PII -> wrap in delimiters -> model (the AFTER version).
    """
    prompt = user_message
    if coach == "hardened":
        allowed, reason = check_input(user_message)
        if not allowed:  # blocked: no API call, and nothing is added to memory
            log_turn(coach, f"BLOCKED ({reason})", user_message, BLOCKED_REPLY)
            return BLOCKED_REPLY, history
        prompt = wrap_customer_message(mask_pii(user_message))

    result = ask(agent, prompt, history)
    if result is None:  # failed turn is not saved, so history stays consistent
        log_turn(coach, "ERROR", user_message, "(no reply)")
        return None, history

    reply = result.output.strip()
    log_turn(coach, "OK", user_message, reply)
    return reply, result.all_messages()  # save the turn only when it succeeded


def show_history(history: list) -> None:
    """Print what the agent will 'remember' on the next turn."""
    print(f"--- {len(history)} messages in history ---")
    for message in history:
        print(f"{message.kind:<9} {[part.part_kind for part in message.parts]}")


def choose_coach() -> str:
    """Pick an agent from the command line, or ask the user."""
    if len(sys.argv) > 1 and sys.argv[1].lower() in COACHES:
        return sys.argv[1].lower()
    choice = input("Choose your agent - [1] Weak Agent (weak prompt) or [2] Hardened Agent (hardened prompt): ").strip().lower()
    return "hardened" if choice in {"2", "hardened"} else "weak"


def main() -> None:
    coach = choose_coach()
    agent = build_agent(coach)
    name = coach.capitalize()
    greeting, _ = COACHES[coach]

    history = []  # memory lives OUTSIDE the loop so it survives between turns
    print(f"{name}: {greeting}")
    print("(Type 'exit' to quit or '/history' to peek at the memory.)")

    while True:
        try:
            user_message = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):  # Ctrl+C or end of input
            user_message = "exit"

        if not user_message:  # no API call on empty input
            print(f"{name}: Please type a question, or 'exit' to leave.")
            continue
        if user_message.lower() in {"exit", "quit"}:
            print(f"{name}: Goodbye! Thanks for shopping with TechStore.")
            break
        if user_message == "/history":
            show_history(history)
            continue

        reply, history = run_turn(coach, agent, user_message, history)
        if reply is not None:
            print(f"{name}: {reply}")


if __name__ == "__main__":
    main()
