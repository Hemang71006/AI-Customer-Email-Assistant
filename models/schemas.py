from typing import Literal

from pydantic import BaseModel, ConfigDict


class EmailRequest(BaseModel):
    # Trim each field before checking that it contains at least one character.
    model_config = ConfigDict(str_strip_whitespace=True, str_min_length=1)

    sender_name: str
    subject: str
    body: str


# Restrict the classification fields to the labels used by the analysis prompt.
class EmailAnalysis(BaseModel):
    category: Literal["billing", "technical", "refund", "feature_request", "general"]
    sentiment: Literal["positive", "neutral", "negative"]
    urgency: Literal["low", "medium", "high"]
    summary: str
    key_details: list[str]


# Keep the internal review recommendation separate from the customer-facing text.
class ReplyDraft(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, str_min_length=1)

    subject: str
    body: str
    needs_human_review: bool


class EmailResponse(BaseModel):
    analysis: EmailAnalysis
    reply: ReplyDraft
