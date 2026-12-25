from typing import Literal

from pydantic import BaseModel


# Restrict the classification fields to the labels used by the analysis prompt.
class EmailAnalysis(BaseModel):
    category: Literal["billing", "technical", "refund", "feature_request", "general"]
    sentiment: Literal["positive", "neutral", "negative"]
    urgency: Literal["low", "medium", "high"]
    summary: str
    key_details: list[str]
