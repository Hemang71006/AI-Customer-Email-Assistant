import json
import logging
from functools import lru_cache

from google.genai import types

from app.config import CONTEXT_TOKEN_BUDGET, GEMINI_MODEL, MAX_OUTPUT_TOKENS, TOKEN_BUDGET_PERCENT
from utils.guardrails import TokenBudgetExceeded


logger = logging.getLogger(__name__)
HTTP_OPTIONS = types.HttpOptions(timeout=30000, retry_options=types.HttpRetryOptions(attempts=1))
FRAMING_MARGIN = 64


@lru_cache(maxsize=1)
def allowed_tokens(client) -> int:
    # Check model limits once per client, including when the configured model changes.
    model = client.models.get(model=GEMINI_MODEL, config={"http_options": HTTP_OPTIONS})
    if MAX_OUTPUT_TOKENS > model.output_token_limit:
        raise RuntimeError("MAX_OUTPUT_TOKENS exceeds the Gemini model limit.")
    context = min(CONTEXT_TOKEN_BUDGET, model.input_token_limit)
    return int(context * (TOKEN_BUDGET_PERCENT / 100))


def check_budget(client, prompt, schema):
    limit = allowed_tokens(client)
    # count_tokens accepts text, so include all roles and the schema as text.
    # The result estimates request size because Gemini frames these separately.
    text = prompt.to_string() + "\nResponse schema: " + json.dumps(schema.model_json_schema())
    count = client.models.count_tokens(
        model=GEMINI_MODEL, contents=text, config={"http_options": HTTP_OPTIONS}
    ).total_tokens
    required = count + FRAMING_MARGIN + MAX_OUTPUT_TOKENS
    logger.info(
        "%s: counted=%d margin=%d output=%d estimated_total=%d allowed=%d",
        schema.__name__, count, FRAMING_MARGIN, MAX_OUTPUT_TOKENS, required, limit,
    )
    if required > limit:
        raise TokenBudgetExceeded(
            f"Token budget exceeded ({required} estimated, {limit} allowed). Shorten the email."
        )
    return prompt
