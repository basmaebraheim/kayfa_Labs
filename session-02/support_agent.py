"""TechStore support agent with memory and basic error handling (Session 2)."""
import os

from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.exceptions import ModelAPIError, ModelHTTPError
from pydantic_ai.models.groq import GroqModel
from pydantic_ai.providers.groq import GroqProvider

load_dotenv()  # read GROQ_API_KEY from .env BEFORE creating the agent
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

MODEL_NAME = "openai/gpt-oss-120b"  # free Groq model (course default: "openai:gpt-4o-mini")
model = GroqModel(MODEL_NAME, provider=GroqProvider(api_key=api_key))

support_agent = Agent(
    model,
    system_prompt=(
        "You are the support assistant for TechStore. "
        "Answer questions about orders, shipping, and returns politely. "
        "If you don't know something, ask the customer for their order number. "
        "Never invent order information."
    ),
)


def show_history(history: list) -> None:
    """Print what the agent will 'remember' on the next turn."""
    print(f"--- {len(history)} messages in history ---")
    for message in history:
        print(f"{message.kind:<9} {[part.part_kind for part in message.parts]}")


history = []
print("TechStore Support. Type 'exit' to quit or '/history' to peek at the memory.")
while True:
    try:
        user_message = input("Customer: ").strip()
    except (KeyboardInterrupt, EOFError):  # Ctrl+C or end of input
        user_message = "exit"

    if not user_message:
        print("Support: Please type your question, or 'exit' to leave.")
        continue
    if user_message.lower() in {"exit", "quit"}:
        print("Support: Thanks for contacting TechStore. Goodbye!")
        break
    if user_message == "/history":
        show_history(history)
        continue

    try:
        result = support_agent.run_sync(user_message, message_history=history)
    except ModelHTTPError as error:  # the API answered with an error code
        if error.status_code == 429:
            print("Support: Too many requests. Please wait a moment and try again.")
        elif error.status_code == 401:
            print("Error: API key rejected. Check GROQ_API_KEY in .env.")
            break
        else:
            print(f"Support: Service error {error.status_code}. Please try again.")
        continue
    except ModelAPIError:  # no answer at all: network down, wrong URL, timeout
        print("Support: I can't reach the AI service. Please try again soon.")
        continue

    history = result.all_messages()  # save the turn only when it succeeded
    print("Support:", result.output)