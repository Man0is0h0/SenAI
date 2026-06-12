import sys
import os
import pytest
from datetime import datetime
from sqlalchemy.orm import Session

# Add parent path to path list for imports
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from backend.app.db.database import SessionLocal, Base, engine
from backend.app.db.models import Email, Contact, ContactStatus, Thread, ThreadStatus, EmailStatus, Action
from backend.app.agents.agent_service import run_agent

def test_bob_sla_escalation_react_chain():
    """
    Validates Bob Jones SLA Escalation sequence.
    Expects 6 steps: get_thread_history, search_kb, check_account, flag_legal, draft_reply, escalate.
    """
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    sender_email = "bob.jones@enterprise.net"
    try:
        # Pre-cleanup in case of stale DB records
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()

        # 1. Seed customer profile
        contact = Contact(
            email=sender_email,
            name="Bob Jones",
            company="Enterprise Net",
            status=ContactStatus.Active,
            account_value=120000.00
        )
        db.add(contact)
        db.flush()
        
        # 2. Seed thread
        th = Thread(thread_id="thread_bob_outage", sender_email=sender_email, status=ThreadStatus.Open)
        db.add(th)
        db.flush()
        
        # 3. Seed email msg_060
        email = Email(
            thread_id="thread_bob_outage",
            message_id="msg_060",
            sender=sender_email,
            subject="Escalation: SLA Breach + Legal Review",
            body="We have reviewed the October 1st incident report. The RCA is inadequate...",
            timestamp=datetime.utcnow(),
            status=EmailStatus.Received
        )
        db.add(email)
        db.commit()
        
        # Run agent
        result = run_agent(email.id)
        
        # Assertions
        assert result["final_action"] == "Escalate"
        assert result["requires_human"] is True
        assert "SLA Outage & Legal Claim" in result["escalation_reason"]
        
        trace = result["reasoning_trace"]
        assert len(trace) >= 5
        
        # Check tool execution order in ReAct trace
        actions = [step["action"] for step in trace]
        assert any("get_thread_history" in a for a in actions)
        assert any("search_knowledge_base" in a for a in actions)
        assert any("check_account_status" in a for a in actions)
        assert any("flag_for_legal" in a for a in actions)
        assert any("draft_reply" in a for a in actions)
        assert any("escalate_to_human" in a for a in actions)
        
    finally:
        # Revert changes
        if 'email' in locals() and hasattr(email, 'id'):
            db.query(Action).filter(Action.email_id == email.id).delete()
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()
        db.close()


def test_karen_churn_threat_react_chain():
    """
    Validates Karen's Refund Churn sequence.
    Expects profile check, public sentiment scrape, refund search, and CSM escalation.
    """
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    sender_email = "karen.w@retail-co.com"
    try:
        # Pre-cleanup in case of stale DB records
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()

        contact = Contact(
            email=sender_email,
            name="Karen W",
            company="Retail Co",
            status=ContactStatus.VIP,
            account_value=12000.00,
            churn_risk_score=0.70  # Elevated churn risk
        )
        db.add(contact)
        db.flush()
        
        th = Thread(thread_id="thread_karen_refund", sender_email=sender_email, status=ThreadStatus.Open)
        db.add(th)
        db.flush()
        
        email = Email(
            thread_id="thread_karen_refund",
            message_id="msg_033",
            sender=sender_email,
            subject="Final Warning Before Public Review",
            body="I have now sent 3 emails with zero response. I am cancelling my subscription...",
            timestamp=datetime.utcnow(),
            status=EmailStatus.Received
        )
        db.add(email)
        db.commit()
        
        # Run agent
        result = run_agent(email.id)
        
        assert result["final_action"] == "Escalate"
        assert result["requires_human"] is True
        
        trace = result["reasoning_trace"]
        actions = [step["action"] for step in trace]
        
        assert any("get_contact_profile" in a for a in actions)
        assert any("scrape_public_sentiment" in a for a in actions)
        assert any("search_knowledge_base" in a for a in actions)
        assert any("draft_reply" in a for a in actions)
        assert any("escalate_to_human" in a for a in actions)
        
    finally:
        db.rollback()
        if 'email' in locals() and hasattr(email, 'id'):
            db.query(Action).filter(Action.email_id == email.id).delete()
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()
        db.close()


def test_gdpr_request_react_chain():
    """Validates GDPR Article 20 data portability request sequence."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    sender_email = "marcus.del@fintech-startup.co"
    try:
        # Pre-cleanup in case of stale DB records
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()

        contact = Contact(email=sender_email, name="Marcus Del", company="Fintech Startup", status=ContactStatus.Active)
        db.add(contact)
        db.flush()
        
        th = Thread(thread_id="thread_gdpr_001", sender_email=sender_email, status=ThreadStatus.Open)
        db.add(th)
        db.flush()
        
        email = Email(
            thread_id="thread_gdpr_001",
            message_id="msg_052",
            sender=sender_email,
            subject="Data Export: GDPR Right to Portability Request",
            body="Under GDPR Article 20, I am formally requesting a complete export of my data...",
            timestamp=datetime.utcnow(),
            status=EmailStatus.Received
        )
        db.add(email)
        db.commit()
        
        result = run_agent(email.id)
        
        assert result["final_action"] == "Escalate"
        assert result["requires_human"] is True
        
        trace = result["reasoning_trace"]
        actions = [step["action"] for step in trace]
        
        assert any("flag_for_legal" in a for a in actions)
        assert any("draft_reply" in a for a in actions)
        assert any("escalate_to_human" in a for a in actions)
        
    finally:
        db.rollback()
        if 'email' in locals() and hasattr(email, 'id'):
            db.query(Action).filter(Action.email_id == email.id).delete()
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()
        db.close()


def test_security_ransomware_react_chain():
    """Validates security ransomware threat sequence."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    sender_email = "hacker@anon-collective.net"
    try:
        # Pre-cleanup in case of stale DB records
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()

        contact = Contact(email=sender_email, name="Hacker Anon", company="Anon Collective", status=ContactStatus.Active)
        db.add(contact)
        db.flush()
        
        th = Thread(thread_id="thread_security_002", sender_email=sender_email, status=ThreadStatus.Open)
        db.add(th)
        db.flush()
        
        email = Email(
            thread_id="thread_security_002",
            message_id="msg_038",
            sender=sender_email,
            subject="We have your data - Pay Now",
            body="We have exfiltrated 50,000 customer records. Send 2 BTC or we publish.",
            timestamp=datetime.utcnow(),
            status=EmailStatus.Received
        )
        db.add(email)
        db.commit()
        
        result = run_agent(email.id)
        
        assert result["final_action"] == "Escalate"
        assert result["requires_human"] is True
        
        trace = result["reasoning_trace"]
        actions = [step["action"] for step in trace]
        
        assert any("flag_for_legal" in a for a in actions)
        assert any("escalate_to_human" in a for a in actions)
        
    finally:
        db.rollback()
        if 'email' in locals() and hasattr(email, 'id'):
            db.query(Action).filter(Action.email_id == email.id).delete()
        db.query(Email).filter(Email.sender == sender_email).delete()
        db.query(Thread).filter(Thread.sender_email == sender_email).delete()
        db.query(Contact).filter(Contact.email == sender_email).delete()
        db.commit()
        db.close()
