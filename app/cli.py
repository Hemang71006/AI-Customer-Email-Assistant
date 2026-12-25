from data.sample_emails import SAMPLE_EMAILS
from models.schemas import EmailAnalysis, ReplyDraft


def read_choice(count: int) -> int:
    while True:
        choice = input("Enter your choice: ").strip()
        if choice in [str(number) for number in range(1, count + 1)]:
            return int(choice)
        print(f"Please enter a number from 1 to {count}.")


def select_sample() -> dict[str, str]:
    print("\nAvailable sample emails")
    for number, email in enumerate(SAMPLE_EMAILS, start=1):
        print(f"{number}. {email['sender_name']} - {email['subject']}")

    email = SAMPLE_EMAILS[read_choice(len(SAMPLE_EMAILS)) - 1]
    print(f"\nFrom: {email['sender_name']}\nSubject: {email['subject']}\n\n{email['body']}")
    return email


def read_required(label: str) -> str:
    while True:
        value = input(f"{label}: ").strip()
        if value:
            return value
        print(f"{label} cannot be empty.")


def read_body(original: str = "") -> str:
    # Preserve paragraph breaks and allow an unchanged body during edits.
    while True:
        print("Enter the body. Type END on a separate line to finish.")
        if original:
            print("Type END immediately to keep the current body.")
        lines = []
        while True:
            line = input()
            if line.strip() == "END":
                break
            lines.append(line)
        body = "\n".join(lines).strip()
        if body or original:
            return body or original
        print("Email body cannot be empty.")


def custom_email() -> dict[str, str]:
    return {
        "sender_name": read_required("Sender name"),
        "subject": read_required("Email subject"),
        "body": read_body(),
    }


def display_analysis(analysis: EmailAnalysis) -> None:
    print("\n--------------- EMAIL ANALYSIS ---------------\n")
    print(f"Category    : {analysis.category.replace('_', ' ').title()}")
    print(f"Sentiment   : {analysis.sentiment.title()}")
    print(f"Urgency     : {analysis.urgency.title()}")
    print(f"Summary     : {analysis.summary}")
    print("\nKey Details:")
    for detail in analysis.key_details:
        print(f"- {detail}")
    if not analysis.key_details:
        print("None reported.")


def review_reply(reply: ReplyDraft) -> str:
    # Edits stay local and never trigger another model request.
    heading = "SUGGESTED REPLY"
    while True:
        print(f"\n--------------- {heading} ---------------\n")
        print(f"Subject: {reply.subject}\n\n{reply.body}")
        print(f"\nHuman Review Recommended: {'Yes' if reply.needs_human_review else 'No'}")
        print("\n--------------- HUMAN REVIEW ---------------\n")
        print("1. Approve reply\n2. Edit reply\n3. Reject reply\n")
        choice = read_choice(3)
        if choice == 1:
            return "approved"
        if choice == 3:
            return "rejected"

        subject = input("New subject (Enter to keep current): ").strip()
        reply.subject = subject or reply.subject
        reply.body = read_body(reply.body)
        heading = "REVISED REPLY"


def main() -> None:
    # Keep decisions and edited drafts only for the current session.
    reviews = []
    while True:
        print("\n========================================")
        print("       AI CUSTOMER EMAIL ASSISTANT")
        print("========================================\n")
        print("1. Select a sample email\n2. Enter a custom email\n3. Exit\n")
        choice = read_choice(3)
        if choice == 3:
            print("Goodbye!")
            return

        email = select_sample() if choice == 1 else custom_email()
        print("\nProcessing email...", flush=True)
        try:
            # The workflow initializes Gemini on import and handles validation retries.
            from workflows.execution import process_email

            response = process_email(email)
        except TimeoutError:
            print("Gemini timed out. Please try again later.")
            continue
        except ValueError:
            print("The generated response failed validation. Please try again.")
            continue
        except RuntimeError as error:
            print(f"Unable to process email: {error}")
            continue

        display_analysis(response.analysis)
        decision = review_reply(response.reply)
        reviews.append((email, response.reply, decision))
        print(f"Reply {decision}. No email was sent.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nSession ended. No email was sent.")
