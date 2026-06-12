import sys
import os
import pytest
from datetime import datetime, timedelta
from sqlalchemy.orm import Session

# Add parent path to path list for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.db.database import SessionLocal, Base, engine
from backend.app.db.models import Email, Contact, ContactStatus, Thread, ThreadStatus, EmailStatus
from backend.app.intelligence.heuristics import run_heuristic_checks
from backend.app.intelligence.sentiment import compute_raw_sentiment, analyze_and_update_sentiment
from backend.app.intelligence.classifier import classify_email_with_llm
from backend.app.intelligence.intelligence_service import process_email_intelligence

def test_security_threat_heuristics():
    """Validates that ransomware and breach warnings trigger Critical security flags."""
    subject = "Production down"
    body = "Your systems are locked. Send 2 BTC to wallet 1A2b3C4d5E6f within 48 hours or we exfiltrate data."
    sender = "extortionist@darkweb.org"
    
    res = run_heuristic_checks(subject, body, sender)
    assert "SECURITY" in res["flags"]
    assert res["security_risk"] is True
    assert res["priority"] == "Critical"


def test_gdpr_compliance_heuristics():
    """Validates that GDPR portability notifications trigger High priority compliance flags."""
    subject = "Data Portability"
    body = "Under GDPR Article 20, I request an export of my account data."
    sender = "compliance-officer@startup.io"
    
    res = run_heuristic_checks(subject, body, sender)
    assert "GDPR" in res["flags"]
    assert res["priority"] == "High"
    assert res["security_risk"] is False


def test_sentiment_deterioration_and_churn_risk():
    """Checks that three consecutive negative emails elevate contact churn risk."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    sender_email = "test.deteriorate@domain.com"
    try:
        # Pre-cleanup in case of stale DB records
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()

        # Create a mock contact
        contact = Contact(email=sender_email, name="Deteriorate Test", status=ContactStatus.Active)
        db.add(contact)
        db.flush()
        
        # Execute first negative email
        res1 = analyze_and_update_sentiment(db, sender_email, -0.6)
        assert res1.is_deteriorating is False
        assert res1.rolling_average == -0.6
        
        # Seed the email logs in the database representing past history
        th = Thread(thread_id="thread_det_1", sender_email=sender_email, status=ThreadStatus.Open)
        db.add(th)
        db.flush()
        
        em1 = Email(
            thread_id="thread_det_1",
            message_id="msg_det_1",
            sender=sender_email,
            timestamp=datetime.utcnow() - timedelta(hours=3),
            sentiment_score=-0.5,
            status=EmailStatus.Replied
        )
        em2 = Email(
            thread_id="thread_det_1",
            message_id="msg_det_2",
            sender=sender_email,
            timestamp=datetime.utcnow() - timedelta(hours=2),
            sentiment_score=-0.7,
            status=EmailStatus.Replied
        )
        db.add(em1)
        db.add(em2)
        db.commit()
        
        # Now trigger the current score (3rd consecutive negative)
        res3 = analyze_and_update_sentiment(db, sender_email, -0.8)
        assert res3.is_deteriorating is True
        # Verify churn risk is elevated above base
        assert res3.churn_risk_score >= 0.5
        
    finally:
        # Revert modifications
        db.rollback()
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()
        db.close()


def test_intelligence_orchestration_flow():
    """Validates the full heuristics -> RAG -> classification -> sentiment sequence."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    sender_email = "marcus.del@fintech-startup.co"
    try:
        # Pre-cleanup in case of stale DB records
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()

        # Initialize DB seed rows
        contact = Contact(email=sender_email, name="Marcus Del", status=ContactStatus.Active)
        db.add(contact)
        db.flush()
        
        th = Thread(thread_id="thread_gdpr_001", sender_email=sender_email, status=ThreadStatus.Open)
        db.add(th)
        db.flush()
        
        email = Email(
            thread_id="thread_gdpr_001",
            message_id="msg_052_test",
            sender=sender_email,
            subject="Data Export: GDPR Right to Portability Request",
            body="Under GDPR Article 20, I am formally requesting a complete export of all personal data...",
            timestamp=datetime.utcnow(),
            status=EmailStatus.Received
        )
        db.add(email)
        db.commit()
        
        # Execute pipeline
        result = process_email_intelligence(db, email.id)
        
        assert result.email_id == email.id
        assert "GDPR" in result.heuristics.flags
        assert result.classification.category == "Compliance"
        assert result.classification.requires_human is True
        
        # Check database persistence on the emails record
        db.refresh(email)
        assert email.category == "Compliance"
        assert email.urgency == "High"
        assert email.requires_human is True
        assert email.sentiment_score is not None
        
    finally:
        # Cleanup
        db.rollback()
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()
        db.close()
