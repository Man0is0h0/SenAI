import json
import logging
from sqlalchemy.orm import Session
from datetime import datetime

from backend.app.db.models import Email, Thread, EmailStatus
from backend.app.rag.retriever import retrieve_relevant_chunks
from backend.app.intelligence.heuristics import run_heuristic_checks
from backend.app.intelligence.classifier import classify_email_with_llm
from backend.app.intelligence.sentiment import compute_raw_sentiment, analyze_and_update_sentiment
from backend.app.intelligence.schemas import (
    HeuristicResult,
    ClassificationResult,
    SentimentResult,
    IntelligenceResult
)
from backend.app.core.events import event_bus, ClassificationCompleted, EscalationTriggered

logger = logging.getLogger("intelligence_service")

def process_email_intelligence(db: Session, email_id: int) -> IntelligenceResult:
    """
    Executes the complete multi-layer intelligence engine on an ingested email:
    Heuristics -> RAG Retrieval -> LLM Classification -> Sentiment Analysis.
    Persists results to the database and raises internal routing events.
    """
    # 1. Fetch email record
    email = db.query(Email).filter(Email.id == email_id).first()
    if not email:
        logger.error(f"Email with ID {email_id} not found in database.")
        raise ValueError(f"Email ID {email_id} not found.")

    # 2. Run Layer 1 Heuristics Pre-filter
    logger.info(f"Running Heuristics checks on email msg_id: {email.message_id}")
    heuristic_data = run_heuristic_checks(
        subject=email.subject or "",
        body=email.body or "",
        sender=email.sender
    )
    
    heuristic_res = HeuristicResult(
        flags=heuristic_data["flags"],
        priority=heuristic_data["priority"],
        security_risk=heuristic_data["security_risk"]
    )

    # 3. Retrieve RAG Policy Context (Layer 2)
    logger.info(f"Retrieving RAG context for email msg_id: {email.message_id}")
    # Search vector index using the email body
    rag_chunks = retrieve_relevant_chunks(db, query=email.body or "", top_k=3)

    # 4. Load Thread History
    # Fetch all previous emails in the same thread, ordered chronologically
    thread_emails = (
        db.query(Email)
        .filter(Email.thread_id == email.thread_id)
        .filter(Email.id != email_id)
        .order_by(Email.timestamp.asc())
        .all()
    )
    history_list = [
        {
            "sender": em.sender,
            "subject": em.subject or "",
            "body": em.body or "",
            "timestamp": em.timestamp
        } for em in thread_emails
    ]

    # 5. Execute Layer 3 LLM Classification Engine
    logger.info(f"Executing LLM classification on email msg_id: {email.message_id}")
    classification_data = classify_email_with_llm(
        sender=email.sender,
        subject=email.subject or "",
        body=email.body or "",
        thread_history=history_list,
        rag_context=rag_chunks
    )

    class_res = ClassificationResult(
        category=classification_data["category"],
        sentiment=classification_data["sentiment"],
        urgency=classification_data["urgency"],
        confidence=classification_data["confidence"],
        requires_human=classification_data["requires_human"],
        entities=classification_data["detected_entities"],
        suggested_reply=classification_data.get("suggested_reply"),
        reason=classification_data.get("reason")
    )

    # 6. Execute Layer 4 Sentiment & Churn Analytics
    logger.info(f"Processing sentiment trend for sender: {email.sender}")
    # Extract raw float score from classification outcomes, or compute rules-based score
    raw_score = classification_data.get("sentiment_score")
    if raw_score is None:
        raw_score = compute_raw_sentiment(
            body=email.body or "",
            category=class_res.category,
            flags=heuristic_res.flags
        )
        
    sentiment_res = analyze_and_update_sentiment(
        db=db,
        sender_email=email.sender,
        current_score=raw_score
    )

    # 7. Persist classification data into the emails table in a transaction
    try:
        email.category = class_res.category
        email.urgency = class_res.urgency
        email.confidence = class_res.confidence
        email.sentiment_score = sentiment_res.sentiment_score
        email.requires_human = class_res.requires_human
        email.raw_entities = json.dumps(class_res.entities)
        email.status = EmailStatus.Processing
        db.commit()
        logger.info(f"Persisted intelligence results for email ID {email_id} successfully.")
    except Exception as err:
        db.rollback()
        logger.error(f"Failed to persist email intelligence stats: {err}")
        raise err

    # 8. Publish Event Notifications to the central Event Bus
    event_bus.publish(
        ClassificationCompleted(
            email_id=email.id,
            thread_id=email.thread_id,
            sender=email.sender,
            category=class_res.category,
            urgency=class_res.urgency,
            sentiment_score=sentiment_res.sentiment_score,
            confidence=class_res.confidence,
            requires_human=class_res.requires_human
        )
    )
    
    # Trigger escalation notifications for Critical items
    if class_res.urgency == "Critical" or class_res.category == "Legal" or heuristic_res.security_risk:
        event_bus.publish(
            EscalationTriggered(
                email_id=email.id,
                thread_id=email.thread_id,
                reason=f"Classification matches {class_res.category} / {class_res.urgency} urgency.",
                urgency=class_res.urgency
            )
        )

    return IntelligenceResult(
        email_id=email_id,
        heuristics=heuristic_res,
        classification=class_res,
        sentiment=sentiment_res
    )
