import os

from dotenv import load_dotenv

# Load settings from .env without overriding existing environment variables.
load_dotenv()

# Treat missing or whitespace-only settings as empty strings.
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "").strip()
