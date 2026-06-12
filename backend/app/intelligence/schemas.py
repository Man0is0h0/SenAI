from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime

class ClassificationResult(BaseModel):
    category: str = Field(..., description="E.g. Complaint, Inquiry, Bug Report, Compliance, Legal, Billing, Spam, Internal, Other")
    sentiment: str = Field(..., description="E.g. Positive, Neutral, Negative, Mixed")
    urgency: str = Field(..., description="E.g. Critical, High, Medium, Low")
    confidence: float = Field(..., ge=0.0, le=1.0, description="LLM classification confidence score")
    requires_human: bool = Field(default=False, description="True if requires human review")
    entities: Dict[str, Any] = Field(default_factory=dict, description="Extracted entities like ticket_ids, order_ids, monetary_amounts")
    suggested_reply: Optional[str] = Field(None, description="Suggested draft response")
    reason: Optional[str] = Field(None, description="Reasoning or description of classification decisions")


class SentimentResult(BaseModel):
    sentiment_score: float = Field(..., ge=-1.0, le=1.0, description="Raw sentiment score of current email")
    rolling_average: float = Field(..., ge=-1.0, le=1.0, description="Rolling average of sentiment scores for this sender")
    is_deteriorating: bool = Field(default=False, description="True if last 3 consecutive emails show deteriorating sentiment")
    churn_risk_score: float = Field(default=0.0, ge=0.0, le=1.0, description="Calculated probability of account churn")


class HeuristicResult(BaseModel):
    flags: List[str] = Field(default_factory=list, description="Triggered heuristic flags (e.g. SPAM, GDPR, LEGAL, SECURITY)")
    priority: str = Field(default="Low", description="Calculated heuristic priority score (Low, Medium, High, Critical)")
    security_risk: bool = Field(default=False, description="True if security threat detected")


class IntelligenceResult(BaseModel):
    email_id: int
    heuristics: HeuristicResult
    classification: ClassificationResult
    sentiment: SentimentResult
    timestamp: datetime = Field(default_factory=datetime.utcnow)
