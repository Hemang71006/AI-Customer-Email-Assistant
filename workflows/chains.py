from models.llm import get_llm
from models.schemas import EmailAnalysis
from prompts.analysis_prompt import analysis_prompt


# Reuse the same Gemini client and validate each response with Pydantic.
analysis_chain = analysis_prompt | get_llm().with_structured_output(EmailAnalysis)


def analyze_email(email: dict[str, str]) -> EmailAnalysis:
    return analysis_chain.invoke(email)


# Run the sample emails only when this module is executed directly.
if __name__ == "__main__":
    from data.sample_emails import SAMPLE_EMAILS

    for email in SAMPLE_EMAILS:
        print(f"\n{email['sender_name']} - {email['subject']}")
        analysis = analyze_email(email)
        print(analysis.model_dump_json(indent=2))
