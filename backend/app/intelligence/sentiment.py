import logging
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Dict, Any

from backend.app.db.models import Email, Contact, ContactStatus
from backend.app.intelligence.schemas import SentimentResult

logger = logging.getLogger("sentiment")

def compute_raw_sentiment(body: str, category: str, flags: List[str]) -> float:
    """
    Computes a raw sentiment score between -1.0 (very negative) and 1.0 (very positive)
    using rule-based analysis of the email body, flags, and classification category.
    """
    body_lower = body.lower()
    score = 0.0
    
    # Base score by category/flags
    if "SECURITY" in flags:
        score -= 0.8
    elif "LEGAL" in flags:
        score -= 0.6
    elif category == "Complaint" or "COMPLAINT" in flags:
        score -= 0.5
    elif "REFUND" in flags:
        score -= 0.3
    elif category == "Feature Request" or "Feature" in category:
        score += 0.2
        
    # Keyword modifiers
    positive_words = [
        "love", "great", "awesome", "perfect", "excellent", "happy", "thanks", "thank you",
        "appreciate", "helpful", "resolved", "solved"
    ]
    negative_words = [
        "unhappy", "angry", "frustrated", "worst", "broken", "useless", "terrible", "bad",
        "fail", "crash", "bug", "overdue", "warning", "suspension", "suspend", "cancel",
        "cease", "desist", "threat", "no response", "ignored", "unacceptable"
    ]
    
    for word in positive_words:
        if word in body_lower:
            score += 0.15
            
    for word in negative_words:
        if word in body_lower:
            score -= 0.2
            
    # Clamp to boundaries
    return max(-1.0, min(1.0, round(score, 2)))


def analyze_and_update_sentiment(
    db: Session,
    sender_email: str,
    current_score: float
) -> SentimentResult:
    """
    Evaluates rolling averages, detects consecutive negative trends, and calculates
    churn risk, updating the contact's database profile.
    """
    # 1. Fetch previous email records from this sender to calculate rolling metrics
    previous_emails = (
        db.query(Email)
        .filter(Email.sender == sender_email)
        .order_by(Email.timestamp.desc())
        .limit(5)
        .all()
    )
    
    # Extract historical sentiment scores, including the current score
    scores = [em.sentiment_score for em in previous_emails if em.sentiment_score is not None]
    if not scores or current_score not in scores:
        scores.insert(0, current_score)
        
    # 2. Compute Rolling Average (last 5 emails)
    rolling_avg = sum(scores) / len(scores) if scores else 0.0
    
    # 3. Detect Deterioration (last 3 consecutive emails having sentiment <= -0.4)
    is_deteriorating = False
    if len(scores) >= 3:
        consecutive_negative = all(s <= -0.4 for s in scores[:3])
        if consecutive_negative:
            is_deteriorating = True
            logger.warning(
                f"Sentiment deterioration warning triggered for sender: {sender_email}"
            )
            
    # 4. Churn Risk Probability Score calculation
    # Base churn risk
    churn_risk = 0.1
    
    # Increase risk if rolling sentiment is negative
    if rolling_avg < 0:
        churn_risk += abs(rolling_avg) * 0.5
        
    # Increase risk if deteriorating
    if is_deteriorating:
        churn_risk += 0.3
        
    # Adjust risk based on contact status
    contact = db.query(Contact).filter(Contact.email == sender_email).first()
    if contact:
        if contact.status == ContactStatus.Blocked:
            churn_risk = 0.0
        elif contact.status == ContactStatus.Churned:
            churn_risk = 1.0
            
    # Clamp probability boundary
    churn_risk_score = max(0.0, min(1.0, round(churn_risk, 2)))
    
    # 5. Persist updates to the CRM contact record
    if contact:
        contact.churn_risk_score = churn_risk_score
        if is_deteriorating and contact.status == ContactStatus.Active:
            # Optionally trigger flag status
            pass
        db.commit()
        logger.info(
            f"Updated CRM contact {sender_email} Churn Risk Score: {churn_risk_score}"
        )
        
    return SentimentResult(
        sentiment_score=current_score,
        rolling_average=round(rolling_avg, 2),
        is_deteriorating=is_deteriorating,
        churn_risk_score=churn_risk_score
    )
