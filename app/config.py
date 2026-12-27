import os

from dotenv import load_dotenv

# Load settings from .env without overriding existing environment variables.
load_dotenv()

# Treat missing or whitespace-only settings as empty strings.
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "").strip()


def positive_int(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError:
        raise RuntimeError(f"{name} must be a positive integer.") from None
    if value <= 0:
        raise RuntimeError(f"{name} must be a positive integer.")
    return value


CONTEXT_TOKEN_BUDGET = positive_int("CONTEXT_TOKEN_BUDGET", 1048576)
TOKEN_BUDGET_PERCENT = positive_int("TOKEN_BUDGET_PERCENT", 30)
MAX_OUTPUT_TOKENS = positive_int("MAX_OUTPUT_TOKENS", 1024)
if TOKEN_BUDGET_PERCENT > 100:
    raise RuntimeError("TOKEN_BUDGET_PERCENT cannot exceed 100.")
