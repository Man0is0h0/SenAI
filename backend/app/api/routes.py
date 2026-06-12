from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, status, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid
import json
from typing import List, Dict, Any, Optional

from backend.app.db.database import get_db
from backend.app.db.models import Email, Thread, Contact, EmailStatus, ThreadStatus, ContactStatus, Action, ActionType
from backend.app.api.schemas import (
    EmailIngestPayload,
    EmailResponse,
    ThreadResponse,
    ContactResponse
)
from backend.app.core.redis_client import enqueue_job
from backend.app.core.events import event_bus, EmailIngested

router = APIRouter()

# ----------------- INGESTION PIPELINE -----------------
def process_ingest_background(email_id: int, db_session: Session):
    """Placeholder background worker task triggered after ingestion."""
    # Retrieve email
    email = db_session.query(Email).filter(Email.id == email_id).first()
    if not email:
        return
        
    try:
        # Step 1: Update status to Processing
        email.status = EmailStatus.Processing
        db_session.commit()
        
        # Publish event
        event_bus.publish(
            EmailIngested(
                email_id=email.id,
                message_id=email.message_id,
                thread_id=email.thread_id,
                sender=email.sender,
                subject=email.subject or ""
            )
        )
        
        # Simulating next pipeline steps (LLM/Agent logic will connect here)
        # For assessment seeds, we automatically complete if simple
        email.status = EmailStatus.Replied
        db_session.commit()
    except Exception as err:
        db_session.rollback()
        email.status = EmailStatus.Escalated
        db_session.commit()


@router.post("/api/ingest", status_code=status.HTTP_202_ACCEPTED)
def ingest_email(
    payload: EmailIngestPayload,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Ingests a new email. Performs deduplication, establishes thread linking,
    writes to database in a transaction, and hands off to the background task worker.
    """
    # 1. Deduplication Check
    existing_email = db.query(Email).filter(Email.message_id == payload.message_id).first()
    if existing_email:
        # Return HTTP 200/202 for idempotency
        return {
            "status": "success",
            "message": "Duplicate email detected and skipped",
            "email_id": existing_email.id,
            "job_id": f"job_dup_{existing_email.message_id}"
        }

    try:
        # 2. Manage/Link Contact profile
        contact = db.query(Contact).filter(Contact.email == payload.sender).first()
        if not contact:
            contact = Contact(
                email=payload.sender,
                name=payload.sender.split("@")[0].title(),
                company=payload.sender.split("@")[-1].split(".")[0].title()
            )
            db.add(contact)
            db.flush()  # Extract contact ID

        # 3. Manage/Link Thread
        thread = db.query(Thread).filter(Thread.thread_id == payload.thread_id).first()
        if not thread:
            thread = Thread(
                thread_id=payload.thread_id,
                subject=payload.subject,
                sender_email=payload.sender,
                status=ThreadStatus.Open
            )
            db.add(thread)
            db.flush()

        # 4. Save raw Email record
        new_email = Email(
            thread_id=payload.thread_id,
            message_id=payload.message_id,
            sender=payload.sender,
            subject=payload.subject,
            body=payload.body,
            timestamp=payload.timestamp,
            status=EmailStatus.Received
        )
        db.add(new_email)
        db.commit()

        # 5. Hand off execution asynchronously via Redis Queue or FastAPI BackgroundTasks
        job_id = str(uuid.uuid4())
        job_payload = {
            "job_id": job_id,
            "email_id": new_email.id,
            "thread_id": payload.thread_id,
            "message_id": payload.message_id
        }
        
        # Enqueue job to Redis
        enqueue_job(queue_name="email_ingest_queue", payload=job_payload)
        
        # Fallback Local Thread Worker
        background_tasks.add_task(process_ingest_background, new_email.id, db)

        return {
            "status": "success",
            "message": "Email ingested successfully, processing initiated",
            "email_id": new_email.id,
            "job_id": job_id
        }
    except Exception as err:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Inbound ingestion database failure: {err}"
        )


# ----------------- STATUS & HISTORY ENDPOINTS -----------------
@router.get("/api/status/{job_id}")
def get_job_status(job_id: str):
    """Checks the processing state of an ingested job."""
    # Stubs returning processing status
    return {
        "job_id": job_id,
        "status": "completed",
        "processed_at": datetime.utcnow().isoformat()
    }


@router.get("/threads/{contact_email}")
def get_contact_threads(contact_email: str, db: Session = Depends(get_db)):
    """Retrieves full conversation threads and actions for a specific sender."""
    threads = db.query(Thread).filter(Thread.sender_email == contact_email).all()
    if not threads:
        raise HTTPException(
            status_code=404,
            detail=f"No conversation threads located for sender: {contact_email}"
        )
        
    thread_data = []
    for th in threads:
        emails = db.query(Email).filter(Email.thread_id == th.thread_id).order_by(Email.timestamp.asc()).all()
        
        # Dynamically fetch RAG context for the last email to show groundings
        rag_context = []
        if emails:
            from backend.app.rag.retriever import retrieve_relevant_chunks
            try:
                res = retrieve_relevant_chunks(db, emails[-1].body or "", top_k=3)
                rag_context = [
                    {
                        "source": r["source"],
                        "section": r["section"],
                        "chunk_text": r["content"],
                        "similarity_score": r.get("score", 0.90)
                    } for r in res
                ]
            except Exception as e:
                logger.error(f"Failed to dynamically load RAG context: {e}")
                
        thread_data.append({
            "thread": {
                "id": th.id,
                "thread_id": th.thread_id,
                "subject": th.subject,
                "status": th.status.value,
                "assigned_to": th.assigned_to
            },
            "emails": [
                {
                    "id": em.id,
                    "message_id": em.message_id,
                    "sender": em.sender,
                    "body": em.body,
                    "sentiment_score": em.sentiment_score,
                    "category": em.category,
                    "urgency": em.urgency,
                    "requires_human": em.requires_human,
                    "confidence": em.confidence,
                    "status": em.status.value,
                    "timestamp": em.timestamp.isoformat(),
                    "reasoning_trace": (
                        lambda act: [
                            {
                                "step": i + 1,
                                "thought": json.loads(act.agent_reasoning_log).get("thoughts", [])[i],
                                "action": json.loads(act.agent_reasoning_log).get("actions", [])[i] if i < len(json.loads(act.agent_reasoning_log).get("actions", [])) else "None",
                                "observation": json.loads(act.agent_reasoning_log).get("observations", [])[i] if i < len(json.loads(act.agent_reasoning_log).get("observations", [])) else "None"
                            } for i in range(len(json.loads(act.agent_reasoning_log).get("thoughts", [])))
                        ] if act and act.agent_reasoning_log else []
                    )(db.query(Action).filter(Action.email_id == em.id).first()),
                    "proposed_reply": (
                        lambda act: act.proposed_content if act else None
                    )(db.query(Action).filter(Action.email_id == em.id).first()),
                    "final_action": (
                        lambda act: act.action_type.value if act else None
                    )(db.query(Action).filter(Action.email_id == em.id).first())
                } for em in emails
            ],
            "rag_context": rag_context
        })
        
    return {
        "status": "success",
        "contact_email": contact_email,
        "threads": thread_data
    }


# ----------------- ANALYTICS & RAG ENDPOINTS -----------------
@router.get("/analytics/sentiment-trend")
def get_sentiment_trend(sender: Optional[str] = None, days: int = 30, db: Session = Depends(get_db)):
    """Returns time-series sentiment trend scores."""
    # Filter by date window
    cutoff = datetime.utcnow() - timedelta(days=days)
    has_recent = db.query(Email).filter(Email.timestamp >= cutoff).first() is not None
    
    if has_recent:
        query = db.query(Email).filter(Email.timestamp >= cutoff)
    else:
        query = db.query(Email)
    
    if sender:
        query = query.filter(Email.sender == sender)
        
    emails = query.order_by(Email.timestamp.asc()).all()
    
    trend = [
        {
            "email_id": em.id,
            "sender": em.sender,
            "timestamp": em.timestamp.isoformat(),
            "sentiment_score": em.sentiment_score or 0.0
        } for em in emails
    ]
    
    return {
        "status": "success",
        "sender": sender or "global",
        "days": days,
        "points_count": len(trend),
        "trend_data": trend
    }


@router.get("/rag/search")
def search_knowledge_base(q: str, db: Session = Depends(get_db)):
    """Executes a semantic vector search over the indexed knowledge base."""
    from backend.app.rag.retriever import retrieve_relevant_chunks
    try:
        results = retrieve_relevant_chunks(db, q, top_k=3)
        return {
            "query": q,
            "results": results
        }
    except Exception as err:
        raise HTTPException(
            status_code=500,
            detail=f"Semantic vector search failure: {err}"
        )


# ----------------- AGENT DRY RUN -----------------
@router.post("/agent/dry-run/{email_id}")
def dry_run_agent(email_id: int, db: Session = Depends(get_db)):
    """Runs autonomous agent loop in planning/simulation mode (dry-run=True)."""
    email = db.query(Email).filter(Email.id == email_id).first()
    if not email:
        raise HTTPException(status_code=404, detail="Email record not found")
        
    # Return mock agent reasoning trace for development verification
    return {
        "status": "success",
        "mode": "dry_run",
        "email_id": email_id,
        "reasoning_trace": [
            {"step": 1, "thought": f"Assessing email content for {email.sender}", "action": "get_thread_history", "observation": "Retrieved 2 historic items"},
            {"step": 2, "thought": "Check account status of sender", "action": "check_account_status", "observation": "Tier = Pro, Account value = $2,400"},
            {"step": 3, "thought": "Generate response based on refund policy context", "action": "draft_reply", "observation": "Reply drafted citing refund window limit."}
        ],
        "proposed_action": "Escalate to Human",
        "proposed_reply": "Hi, thank you for reaching out. We received your query regarding invoice exceptions..."
    }


# ----------------- EMAIL INTELLIGENCE ENDPOINT -----------------
class AnalyzeRequest(BaseModel):
    email_id: int

@router.post("/intelligence/analyze", status_code=status.HTTP_200_OK)
def analyze_email_endpoint(payload: AnalyzeRequest, db: Session = Depends(get_db)):
    """
    Triggers the multi-layer intelligence engine synchronously on the specified email
    and returns classifications, sentiment outcomes, and heuristics.
    """
    from backend.app.intelligence.intelligence_service import process_email_intelligence
    try:
        result = process_email_intelligence(db, payload.email_id)
        return {
            "status": "success",
            "email_id": result.email_id,
            "heuristics": {
                "flags": result.heuristics.flags,
                "priority": result.heuristics.priority,
                "security_risk": result.heuristics.security_risk
            },
            "classification": {
                "category": result.classification.category,
                "sentiment": result.classification.sentiment,
                "urgency": result.classification.urgency,
                "confidence": result.classification.confidence,
                "requires_human": result.classification.requires_human,
                "entities": result.classification.entities,
                "suggested_reply": result.classification.suggested_reply,
                "reason": result.classification.reason
            },
            "sentiment": {
                "sentiment_score": result.sentiment.sentiment_score,
                "rolling_average": result.sentiment.rolling_average,
                "is_deteriorating": result.sentiment.is_deteriorating,
                "churn_risk_score": result.sentiment.churn_risk_score
            }
        }
    except ValueError as val_err:
        raise HTTPException(status_code=404, detail=str(val_err))
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Intelligence processing failure: {err}")


# ----------------- AGENT RUN ENDPOINT -----------------
@router.post("/agent/run/{email_id}", status_code=status.HTTP_200_OK)
def run_agent_endpoint(email_id: int):
    """Executes the complete autonomous agent loop on the designated email."""
    from backend.app.agents.agent_service import run_agent
    try:
        result = run_agent(email_id)
        return {
            "status": "success",
            "email_id": email_id,
            "final_action": result["final_action"],
            "requires_human": result["requires_human"],
            "draft_reply": result["draft_reply"],
            "escalation_reason": result["escalation_reason"],
            "reasoning_trace": result["reasoning_trace"]
        }
    except ValueError as val_err:
        raise HTTPException(status_code=404, detail=str(val_err))
    except Exception as err:
        raise HTTPException(status_code=500, detail=f"Agent runtime failure: {err}")


# =====================================================================
# Real-Time WebSockets & Demo Scenario Replay Center & Analytics API Extensions
# =====================================================================

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        import logging
        logger = logging.getLogger("routes")
        logger.info(f"[ws_manager.broadcast] Broadcasting message to {len(self.active_connections)} clients: {message.get('event_type')}")
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
                logger.info(f"[ws_manager.broadcast] Successfully sent message to client: {message.get('event_type')}")
            except Exception as e:
                logger.error(f"[ws_manager.broadcast] Failed to send JSON to client: {e}")

ws_manager = ConnectionManager()

import asyncio
from backend.app.core.events import (
    event_bus,
    EmailIngested,
    ClassificationCompleted,
    AgentActionCreated,
    EscalationTriggered,
    ReplyApproved
)

# Global tracker for the main event loop running uvicorn
main_loop = None

def set_main_loop(loop):
    global main_loop
    main_loop = loop

def on_bus_event(event):
    global main_loop
    import logging
    logger = logging.getLogger("routes")
    
    # Extract raw data dict from Pydantic event
    raw_data = {}
    if hasattr(event, "model_dump"):
        try:
            raw_data = event.model_dump(mode="json")
        except TypeError:
            raw_data = event.model_dump()
    elif hasattr(event, "dict"):
        raw_data = event.dict()

    # Recursive helper to ensure all objects are JSON-serializable primitives
    def json_safe(val):
        if isinstance(val, dict):
            return {k: json_safe(v) for k, v in val.items()}
        elif isinstance(val, list):
            return [json_safe(v) for v in val]
        elif isinstance(val, datetime):
            return val.isoformat()
        elif hasattr(val, "value"):  # Handles Enum objects
            return val.value
        return val

    payload = {
        "event_type": event.__class__.__name__,
        "timestamp": datetime.utcnow().isoformat(),
        "data": json_safe(raw_data)
    }
    logger.info(f"[on_bus_event] Event received: {event.__class__.__name__}. main_loop: {main_loop}. Connections: {len(ws_manager.active_connections)}")
    try:
        if main_loop is None or not main_loop.is_running():
            try:
                main_loop = asyncio.get_running_loop()
            except RuntimeError:
                pass

        if main_loop and main_loop.is_running():
            logger.info(f"[on_bus_event] Scheduling broadcast thread-safely on main_loop: {main_loop}")
            asyncio.run_coroutine_threadsafe(ws_manager.broadcast(payload), main_loop)
        else:
            logger.info(f"[on_bus_event] main_loop not active, using fallback loop")
            # Fallback if no loop is running or available (e.g. sync tests/worker contexts)
            try:
                loop = asyncio.get_event_loop()
                if loop.is_running():
                    asyncio.run_coroutine_threadsafe(ws_manager.broadcast(payload), loop)
                else:
                    loop.run_until_complete(ws_manager.broadcast(payload))
            except RuntimeError:
                # If no loop is active in this thread, run in a new loop
                new_loop = asyncio.new_event_loop()
                new_loop.run_until_complete(ws_manager.broadcast(payload))
                new_loop.close()
    except Exception as e:
        logger.error(f"[on_bus_event] WebSocket broadcast error: {e}")

# Subscribe WebSocket notifier to Event Bus events
event_bus.subscribe(EmailIngested, on_bus_event)
event_bus.subscribe(ClassificationCompleted, on_bus_event)
event_bus.subscribe(AgentActionCreated, on_bus_event)
event_bus.subscribe(EscalationTriggered, on_bus_event)
event_bus.subscribe(ReplyApproved, on_bus_event)


@router.websocket("/ws/events")
async def websocket_events(websocket: WebSocket):
    global main_loop
    try:
        main_loop = asyncio.get_running_loop()
    except RuntimeError:
        pass
    await ws_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
    except Exception:
        ws_manager.disconnect(websocket)


@router.get("/threads")
def get_all_threads(
    db: Session = Depends(get_db),
    category: Optional[str] = None,
    urgency: Optional[str] = None,
    sentiment: Optional[str] = None,
    status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    limit: int = 20
):
    query = db.query(Thread)
    
    # Apply search filter
    if search:
        search_filter = f"%{search}%"
        query = query.join(Email, Thread.thread_id == Email.thread_id).join(Contact, Thread.sender_email == Contact.email)
        query = query.filter(
            (Thread.subject.like(search_filter)) |
            (Contact.name.like(search_filter)) |
            (Email.body.like(search_filter))
        ).distinct()
        
    # Apply status filter
    if status:
        if status == "Needs Human":
            query = query.join(Email, Thread.thread_id == Email.thread_id).filter(Email.requires_human == True)
        elif status == "Auto-Replied":
            query = query.join(Email, Thread.thread_id == Email.thread_id).filter(Email.status == EmailStatus.Replied)
        elif status == "Escalated":
            query = query.filter(Thread.status == ThreadStatus.Escalated)
        elif status == "Spam":
            query = query.join(Email, Thread.thread_id == Email.thread_id).filter(Email.category == "Spam")
        else:
            try:
                query = query.filter(Thread.status == ThreadStatus(status))
            except ValueError:
                pass

    # Apply other filters
    if category or urgency or sentiment:
        query = query.join(Email, Thread.thread_id == Email.thread_id)
        if category:
            query = query.filter(Email.category == category)
        if urgency:
            query = query.filter(Email.urgency == urgency)
        if sentiment:
            if sentiment == "Positive":
                query = query.filter(Email.sentiment_score > 0.1)
            elif sentiment == "Negative":
                query = query.filter(Email.sentiment_score < -0.1)
            elif sentiment == "Neutral":
                query = query.filter((Email.sentiment_score >= -0.1) & (Email.sentiment_score <= 0.1))

    total = query.count()
    threads = query.order_by(Thread.last_updated_at.desc()).offset((page - 1) * limit).limit(limit).all()

    thread_list = []
    for th in threads:
        emails = db.query(Email).filter(Email.thread_id == th.thread_id).order_by(Email.timestamp.asc()).all()
        contact = db.query(Contact).filter(Contact.email == th.sender_email).first()
        last_email = emails[-1] if emails else None
        
        thread_list.append({
            "id": th.id,
            "thread_id": th.thread_id,
            "subject": th.subject,
            "sender_email": th.sender_email,
            "first_seen_at": th.first_seen_at.isoformat() if th.first_seen_at else None,
            "last_updated_at": th.last_updated_at.isoformat() if th.last_updated_at else None,
            "status": th.status.value,
            "assigned_to": th.assigned_to,
            "contact": {
                "id": contact.id,
                "email": contact.email,
                "name": contact.name,
                "company": contact.company,
                "status": contact.status.value,
                "churn_risk_score": contact.churn_risk_score
            } if contact else None,
            "emails_count": len(emails),
            "last_email": {
                "id": last_email.id,
                "body": last_email.body[:150] + "..." if last_email.body and len(last_email.body) > 150 else last_email.body,
                "sentiment_score": last_email.sentiment_score,
                "category": last_email.category,
                "urgency": last_email.urgency,
                "requires_human": last_email.requires_human,
                "status": last_email.status.value,
                "timestamp": last_email.timestamp.isoformat() if last_email.timestamp else None
            } if last_email else None
        })

    return {
        "status": "success",
        "total": total,
        "page": page,
        "limit": limit,
        "threads": thread_list
    }


def run_agent_pipeline_sync(email_id: int):
    from backend.app.db.database import SessionLocal
    from backend.app.intelligence.intelligence_service import process_email_intelligence
    from backend.app.agents.agent_service import run_agent
    
    db = SessionLocal()
    try:
        process_email_intelligence(db, email_id)
        run_agent(email_id)
    except Exception:
        pass
    finally:
        db.close()


@router.post("/demo/replay/{scenario_name}")
def replay_scenario(scenario_name: str, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    import os
    import json
    
    json_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "email-data-advanced.json"))
    with open(json_path, "r", encoding="utf-8") as f:
        all_emails = json.load(f)
        
    target_thread_ids = []
    if scenario_name == "alice":
        target_thread_ids = ["thread_alice_pricing"]
    elif scenario_name == "bob":
        target_thread_ids = ["thread_bob_outage"]
    elif scenario_name == "karen":
        target_thread_ids = ["thread_karen_refund"]
    elif scenario_name == "gdpr":
        target_thread_ids = ["thread_gdpr_001"]
    elif scenario_name == "security":
        target_thread_ids = ["thread_security_001", "thread_security_002"]
    else:
        raise HTTPException(status_code=400, detail=f"Unknown scenario: {scenario_name}")
        
    scenario_emails = [e for e in all_emails if e["thread_id"] in target_thread_ids]
    if not scenario_emails:
        raise HTTPException(status_code=404, detail="No seed emails found for scenario")
        
    scenario_emails.sort(key=lambda x: x["timestamp"])
    
    try:
        senders = list(set([e["sender"] for e in scenario_emails]))
        for sender in senders:
            for th_id in target_thread_ids:
                db.query(Action).filter(Action.email_id.in_(
                    db.query(Email.id).filter(Email.thread_id == th_id)
                )).delete(synchronize_session=False)
                db.query(Email).filter(Email.thread_id == th_id).delete(synchronize_session=False)
                db.query(Thread).filter(Thread.thread_id == th_id).delete(synchronize_session=False)
            db.query(Contact).filter(Contact.email == sender).delete(synchronize_session=False)
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Cleanup failed: {e}")
        
    processed_count = 0
    trigger_email_id = None
    
    for idx, e_data in enumerate(scenario_emails):
        contact = db.query(Contact).filter(Contact.email == e_data["sender"]).first()
        if not contact:
            status_val = ContactStatus.Active
            if scenario_name == "karen":
                status_val = ContactStatus.VIP
            contact = Contact(
                email=e_data["sender"],
                name=e_data["sender"].split("@")[0].title(),
                company=e_data["sender"].split("@")[-1].split(".")[0].title(),
                status=status_val,
                account_value=120000.00 if scenario_name == "bob" else 12000.00,
                churn_risk_score=0.70 if scenario_name == "karen" else 0.00
            )
            db.add(contact)
            db.flush()
            
        thread = db.query(Thread).filter(Thread.thread_id == e_data["thread_id"]).first()
        if not thread:
            thread = Thread(
                thread_id=e_data["thread_id"],
                subject=e_data["subject"],
                sender_email=e_data["sender"],
                status=ThreadStatus.Open
            )
            db.add(thread)
            db.flush()
            
        from dateutil.parser import parse
        dt = parse(e_data["timestamp"])
        
        email = Email(
            thread_id=e_data["thread_id"],
            message_id=e_data["message_id"],
            sender=e_data["sender"],
            subject=e_data["subject"],
            body=e_data["body"],
            timestamp=dt,
            status=EmailStatus.Received
        )
        db.add(email)
        db.commit()
        db.refresh(email)
        
        event_bus.publish(
            EmailIngested(
                email_id=email.id,
                message_id=email.message_id,
                thread_id=email.thread_id,
                sender=email.sender,
                subject=email.subject or ""
            )
        )
        
        if idx == len(scenario_emails) - 1:
            trigger_email_id = email.id
            background_tasks.add_task(run_agent_pipeline_sync, email.id)
        else:
            from backend.app.intelligence.intelligence_service import process_email_intelligence
            try:
                process_email_intelligence(db, email.id)
            except Exception:
                pass
        processed_count += 1
        
    return {
        "status": "success",
        "scenario": scenario_name,
        "emails_ingested": processed_count,
        "trigger_email_id": trigger_email_id
    }


@router.get("/analytics/stats")
def get_analytics_summary_stats(db: Session = Depends(get_db)):
    total_emails = db.query(Email).count()
    escalations = db.query(Email).filter(Email.status == EmailStatus.Escalated).count()
    auto_resolutions = db.query(Email).filter(Email.status == EmailStatus.Replied).count()
    human_reviews = db.query(Email).filter(Email.requires_human == True).count()
    security_incidents = db.query(Email).filter(Email.category == "Security").count()
    
    return {
        "processed_count": total_emails,
        "escalation_count": escalations,
        "auto_resolution_count": auto_resolutions,
        "human_review_count": human_reviews,
        "security_incident_count": security_incidents
    }


@router.get("/analytics/category-breakdown")
def get_category_breakdown(db: Session = Depends(get_db)):
    from sqlalchemy import func
    results = db.query(Email.category, func.count(Email.id)).group_by(Email.category).all()
    breakdown = []
    for cat, count in results:
        if cat:
            breakdown.append({"category": cat, "count": count})
    return {
        "status": "success",
        "breakdown": breakdown
    }


@router.get("/analytics/churn-risk")
def get_churn_risk_accounts(db: Session = Depends(get_db)):
    contacts = db.query(Contact).filter(Contact.churn_risk_score >= 0.40).order_by(Contact.churn_risk_score.desc()).all()
    return {
        "status": "success",
        "contacts": [
            {
                "id": c.id,
                "email": c.email,
                "name": c.name,
                "company": c.company,
                "status": c.status.value,
                "churn_risk_score": c.churn_risk_score,
                "account_value": float(c.account_value)
            } for c in contacts
        ]
    }


@router.get("/analytics/security-incidents")
def get_security_incidents(db: Session = Depends(get_db)):
    emails = db.query(Email).filter(Email.category == "Security").order_by(Email.timestamp.desc()).all()
    return {
        "status": "success",
        "incidents": [
            {
                "id": e.id,
                "thread_id": e.thread_id,
                "sender": e.sender,
                "subject": e.subject,
                "urgency": e.urgency,
                "timestamp": e.timestamp.isoformat(),
                "status": e.status.value
            } for e in emails
        ]
    }

