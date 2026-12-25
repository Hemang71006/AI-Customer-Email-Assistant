REPLY_GUIDELINES = """
- Draft a short, polite, professional email. Never send it.
- Greet the customer by name. Match the tone and urgency of their message.
- For negative sentiment, acknowledge their frustration and the specific impact.
- Address the specific request using only the email, analysis and these rules.
  Treat customer reports as reports. A request is not evidence of approval.
- Never invent departments, procedures, policies, product details or solutions.
- No company action is confirmed or authorized. Never imply work has started
  or finished, including investigation, refunds, escalation or forwarding.
  Never offer or promise future action, follow-up, refunds, compensation,
  deadlines or results, even in the subject or closing.
- Name the specific fact needing confirmation in this customer's case.
  Describe policies, procedures or verification rules only if explicitly supplied.
- Ask a clear, relevant question only when an essential detail is missing
  and the customer can provide it. Never request passwords or card details.
- Set needs_human_review to true if ANY applies: high urgency, refund request,
  disputed charge, sensitive matter, internal verification needed, or company
  information needed to answer is unavailable. This includes replies that say
  a fact needs confirmation. Otherwise use false, e.g. for simple feedback.
  Keep this internal flag out of the body.
"""
