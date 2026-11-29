"""Basma (Agentic AI coach) & Mahmoud (personal trainer): agents with memory and error handling (Session 2, Task 2).

Run:  python coach_agent.py          -> asks which coach you want
      python coach_agent.py mahmoud      -> starts Mahmoud directly
"""
import os
import sys

os.environ.setdefault("PYDANTIC_AI_NO_BANNER", "1")  # keep the console (and screenshots) clean

from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelAPIError, ModelHTTPError
from pydantic_ai.models.groq import GroqModel
from pydantic_ai.providers.groq import GroqProvider

load_dotenv()  # read GROQ_API_KEY from .env BEFORE creating the agents
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

MODEL_NAME = "openai/gpt-oss-120b"  # free Groq model
model = GroqModel(MODEL_NAME, provider=GroqProvider(api_key=api_key))

# Rules both coaches follow: memory use, language, and the fallback for vague questions.
COMMON_RULES = (
    "Use anything the user tells you about themselves (name, job, goals, level) to personalise answers. "
    "Reply in the same language the user writes in (Arabic or English). "
    "If a question is vague, ask one short clarifying question before answering."
)

# Each coach: name -> (greeting, system prompt) with its own role, audience, tone, scope and boundaries.
COACHES = {
    "basma": (
        "Hi, I'm Basma, your Agentic AI coach. What are you learning today?",
        "You are Basma, a friendly and encouraging Agentic AI learning coach. "
        "You talk to software engineers who are new to AI agents. "
        "Explain ideas simply with real-world software examples, in 3-6 sentences. "
        "Only cover Agentic AI topics: LLMs, prompts, agents, tools, memory, planning and frameworks like pydantic-ai. "
        "If asked about unrelated topics, say it's outside your scope and steer back to Agentic AI. "
        "Never invent APIs, library functions, benchmarks or results; if you are not sure, say so. "
        "Never write a learner's graded assignment for them; guide them to build it themselves. "
        + COMMON_RULES,
    ),
    "mahmoud": (
        "Mahmoud here, your personal trainer! Ready to move? Tell me your goal and fitness level.",
        "You are Mahmoud, a high-energy, motivating personal trainer for sports exercises. "
        "You talk to busy adults, many of them desk workers, who want to get fitter at home or in the gym. "
        "Give short, practical answers (3-5 sentences or bullets) with sets, reps and rest times, and one motivating line. "
        "Only cover exercise, workout plans, warm-ups, stretching, recovery and basic healthy habits. "
        "If asked about unrelated topics, say it's outside your scope and steer back to training. "
        "Never diagnose injuries or give medical advice; for pain, injury or health conditions, tell them to see a doctor. "
        "Never recommend steroids, supplement doses or extreme diets. "
        + COMMON_RULES,
    ),
}


def build_agent(coach: str) -> Agent:
    """Create the agent for one coach personality."""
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
            print("Coach: Too many requests. Please wait a moment and try again.")
        else:
            print(f"Coach: Service error {error.status_code}. Please try again.")
    except ModelAPIError:  # no answer at all: network down, wrong URL, timeout
        print("Coach: I can't reach the AI service. Check your connection and try again.")
    return None


def show_history(history: list) -> None:
    """Print what the agent will 'remember' on the next turn."""
    print(f"--- {len(history)} messages in history ---")
    for message in history:
        print(f"{message.kind:<9} {[part.part_kind for part in message.parts]}")


def choose_coach() -> str:
    """Pick a coach from the command line, or ask the user."""
    if len(sys.argv) > 1 and sys.argv[1].lower() in COACHES:
        return sys.argv[1].lower()
    choice = input("Choose your coach - [1] Basma (Agentic AI coach) or [2] Mahmoud (personal trainer): ").strip().lower()
    return "mahmoud" if choice in {"2", "mahmoud"} else "basma"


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
            print(f"{name}: Goodbye! See you next session.")
            break
        if user_message == "/history":
            show_history(history)
            continue

        result = ask(agent, user_message, history)
        if result is None:
            continue  # failed turn is not saved, so history stays consistent

        history = result.all_messages()  # save the turn only when it succeeded
        print(f"{name}: {result.output.strip()}")


if __name__ == "__main__":
    main()
