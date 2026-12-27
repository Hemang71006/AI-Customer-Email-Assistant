from json import JSONDecodeError

from langchain_core.exceptions import OutputParserException
from pydantic import ValidationError

from models.llm import get_llm
from models.schemas import EmailAnalysis, ReplyDraft
from prompts.analysis_prompt import analysis_prompt
from prompts.reply_prompt import reply_prompt
from utils.guardrails import TokenBudgetExceeded, UnsafeOutput, check_output, validate_email
from utils.token_manager import check_budget


# Keep configuration errors separate from invalid model responses.
try:
    llm = get_llm()
except ValueError:
    raise RuntimeError("Check GOOGLE_API_KEY and GEMINI_MODEL in .env.") from None

# This Gemini integration counts the initial request as one attempt.
llm.max_retries = 1
llm.timeout = 30


def _build_chain(prompt, schema):
    # Count each rendered prompt before generation, including corrective retries.
    def check_tokens(rendered):
        return check_budget(llm.client, rendered, schema)

    return prompt | check_tokens | llm.with_structured_output(schema)


analysis_chain = _build_chain(analysis_prompt, EmailAnalysis)
reply_chain = _build_chain(reply_prompt, ReplyDraft)


def _validation_feedback(error):
    if isinstance(error, UnsafeOutput):
        return str(error)
    # LangChain can wrap a Pydantic error inside a parser exception.
    cause = error if isinstance(error, ValidationError) else error.__cause__
    if isinstance(cause, ValidationError):
        issue = cause.errors()[0]
        field = ".".join(map(str, issue["loc"])) or "response"
        return f"Correct {field}: {issue['msg']}."
    return "Return one valid JSON object matching the required schema."


def _invoke(chain, inputs, stage, analysis=None):
    # Retry only the chain whose output failed validation or safety checks.
    feedback = ""
    for attempt in range(2):
        try:
            result = chain.invoke({**inputs, "feedback": feedback})
            check_output(result, analysis)
            return result
        except TokenBudgetExceeded:
            raise
        except (OutputParserException, ValidationError, JSONDecodeError, UnsafeOutput) as error:
            detail = _validation_feedback(error)
            if attempt == 1:
                raise ValueError(f"{stage} failed validation twice. {detail}") from None
            feedback = f"Previous output was invalid. {detail} Return all required fields."
        except Exception as error:
            code = getattr(error, "code", None)
            # Avoid exposing request details from provider exceptions.
            is_timeout = isinstance(error, TimeoutError) or "timeout" in type(error).__name__.lower()
            if is_timeout or code in (408, 504):
                raise TimeoutError(f"{stage}: Gemini request timed out.") from None
            if code == 429:
                raise RuntimeError(f"{stage}: Gemini quota or rate limit reached.") from None
            if code == 503:
                raise RuntimeError(f"{stage}: Gemini is temporarily unavailable (503).") from None
            raise RuntimeError(
                f"{stage}: Gemini request failed. Check API access, model and network."
            ) from None


def analyze_email(email: dict[str, str]) -> EmailAnalysis:
    return _invoke(analysis_chain, validate_email(email), "Email analysis")


def generate_reply(email: dict[str, str], analysis: EmailAnalysis) -> ReplyDraft:
    # Also protect direct calls to the reply chain.
    inputs = validate_email(email)
    inputs["analysis"] = analysis.model_dump_json()
    return _invoke(reply_chain, inputs, "Reply generation", analysis)


# Run the sample emails only when this module is executed directly.
if __name__ == "__main__":
    from data.sample_emails import SAMPLE_EMAILS

    for email in SAMPLE_EMAILS:
        print(f"\n{email['sender_name']} - {email['subject']}")
        analysis = analyze_email(email)
        print(analysis.model_dump_json(indent=2))
