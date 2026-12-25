from models.schemas import EmailResponse
from workflows.chains import analyze_email, generate_reply


def process_email(email: dict[str, str]) -> EmailResponse:
    # Keep the validated analysis available throughout reply generation.
    analysis = analyze_email(email)
    reply = generate_reply(email, analysis)
    return EmailResponse(analysis=analysis, reply=reply)


if __name__ == "__main__":
    from data.sample_emails import SAMPLE_EMAILS

    for email in SAMPLE_EMAILS:
        print(f"\n{email['sender_name']} - {email['subject']}")
        print(process_email(email).model_dump_json(indent=2))
