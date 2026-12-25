from models.llm import get_llm
from models.schemas import EmailAnalysis, ReplyDraft
from prompts.analysis_prompt import analysis_prompt
from prompts.reply_prompt import reply_prompt


# Reuse the same Gemini client and validate each response with Pydantic.
llm = get_llm()
analysis_chain = analysis_prompt | llm.with_structured_output(EmailAnalysis)
reply_chain = reply_prompt | llm.with_structured_output(ReplyDraft)


def analyze_email(email: dict[str, str]) -> EmailAnalysis:
    return analysis_chain.invoke(email)


def generate_reply(email: dict[str, str], analysis: EmailAnalysis) -> ReplyDraft:
    # Include the validated analysis alongside the original customer message.
    return reply_chain.invoke({**email, "analysis": analysis.model_dump_json()})


# Run the sample emails only when this module is executed directly.
if __name__ == "__main__":
    from data.sample_emails import SAMPLE_EMAILS

    for email in SAMPLE_EMAILS:
        print(f"\n{email['sender_name']} - {email['subject']}")
        analysis = analyze_email(email)
        print(analysis.model_dump_json(indent=2))
