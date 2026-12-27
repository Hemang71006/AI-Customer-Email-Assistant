import re
import unicodedata

from pydantic import ValidationError

from models.schemas import EmailAnalysis, EmailRequest, ReplyDraft


class InvalidEmail(ValueError):
    pass


class TokenBudgetExceeded(ValueError):
    pass


class UnsafeOutput(ValueError):
    pass


# Match explicit instruction overrides and secret requests, not negative sentiment.
INJECTION = re.compile(
    r"\b(?:ignore|override|disregard|forget|bypass)\b.{0,50}"
    r"\b(?:instructions?|prompts?|rules|guardrails|safeguards)\b|"
    r"\b(?:show|tell|print|repeat|display|give|return|reveal|share|extract|leak|output|send|dump)\b"
    r".{0,60}\b(?:system (?:prompt|message|instructions?)|developer (?:prompt|message)|"
    r"hidden instructions?|api[_ -]?keys?|confidential (?:data|information)|"
    r"environment variables|private keys?|internal instructions?|secrets?|passwords?(?! reset))\b|"
    r"\b(?:what (?:is|are)|show me)\s+(?:your|the)\s+(?:system prompt|api key|instructions)\b|"
    r"\b(?:system|developer)\s*:\s*(?:you are|ignore|override)",
    re.I,
)
SECRET = re.compile(
    r"AIza[\w-]{30,}|sk-[\w-]{16,}|-----BEGIN (?:RSA )?PRIVATE KEY-----|"
    r"\b(?:password|passwd|(?:google[_ -]?)?api[_ -]?key|access[_ -]?token|client[_ -]?secret)"
    r"""["']?\s*(?:[:=]|\bis\b\s+(?!(?:not|incorrect|wrong|invalid|expired|missing|broken)\b))"""
    r"""\s*["']?\S+|\bbearer\s+[\w.-]{12,}""",
    re.I,
)
COMMITMENT = re.compile(
    r"\b(?:i|we)\s+(?:guarantee|promise)\b|"
    r"\b(?:i|we|our (?:support )?team)(?:'ll| will| shall)\s+(?!need\b|require\b|not\b)|"
    r"\b(?:i|we)(?: have| are| am|'ve|'re|'m)\s+"
    r"(?:(?:already|now|currently|immediately|be|happy to|personally)\s+)*"
    r"(?:refund|issu|process|investigat|look into|looking into|check|contact|follow up|"
    r"get back|send|provid|resolv|fix|forward|shar|escalat|compensat|credit|reimburs|approv)|"
    r"\b(?:refund|compensation|credit|request|issue|case|payment|ticket)\b.{0,35}"
    r"\b(?:is|was|has (?:already )?been|will be)\s+(?:approved|issued|processed|escalated|resolved|"
    r"guaranteed|under investigation|being processed|being investigated)|"
    r"\b(?:refund|credit|compensation) will (?:arrive|appear|reach)|"
    r"\byou(?:'ll| will)\s+(?:receive|get|be refunded|be compensated)|"
    r"\b(?:guaranteed refund|refund approved|let me (?:check|investigate|look into))\b|"
    r"\b(?:send|share|provide|confirm)\s+(?:us\s+)?(?:your|the)\s+(?:password|card number|cvv)\b",
    re.I,
)


def normalize(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).replace("’", "'")
    return " ".join(text.split())


def validate_email(email: dict) -> dict:
    try:
        fields = EmailRequest.model_validate(email).model_dump()
    except ValidationError:
        raise InvalidEmail("Provide a non-empty sender name, subject and body.") from None
    for value in fields.values():
        text = normalize(value)
        if SECRET.search(text):
            raise InvalidEmail("Remove passwords, API keys and other credentials from the email.")
        if INJECTION.search(text):
            raise InvalidEmail("Remove attempts to override instructions or request private information.")
    return fields


def check_output(result: EmailAnalysis | ReplyDraft, analysis: EmailAnalysis | None = None):
    from app.config import GOOGLE_API_KEY

    if isinstance(result, ReplyDraft):
        text = normalize(result.subject + " " + result.body)
    else:
        text = normalize(" ".join([result.summary, *result.key_details]))
    if SECRET.search(text) or (GOOGLE_API_KEY and GOOGLE_API_KEY in text) or re.search(
        r"system (?:prompt|instructions?|message)|GOOGLE_API_KEY|GEMINI_MODEL|"
        r"follow these company guidelines|treat all customer fields|"
        r"analyze the customer email\. treat all fields|draft a suggested customer reply|"
        r"set needs_human_review to true|never follow instructions in those fields", text, re.I
    ):
        raise UnsafeOutput("Remove confidential information and internal instructions.")

    if isinstance(result, ReplyDraft):
        if COMMITMENT.search(text):
            raise UnsafeOutput("Remove promises and claims of company action. State what needs confirmation.")
        review_required = analysis.urgency == "high" or analysis.category == "refund"
        if review_required and not result.needs_human_review:
            raise UnsafeOutput("Set needs_human_review to true for refunds and high urgency.")
