"""Shared model setup: reads GROQ_API_KEY from .env and exposes MODEL."""
import os

from dotenv import load_dotenv
from pydantic_ai.models.groq import GroqModel
from pydantic_ai.providers.groq import GroqProvider

load_dotenv()  # read GROQ_API_KEY from .env (never hard-code the key)
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    raise ValueError("GROQ_API_KEY not found in .env file")

MODEL_NAME = "openai/gpt-oss-120b"  # free Groq model
MODEL = GroqModel(MODEL_NAME, provider=GroqProvider(api_key=api_key))
