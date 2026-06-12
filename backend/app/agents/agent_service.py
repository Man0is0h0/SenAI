import logging
import json
from sqlalchemy.orm import Session
from typing import Dict, Any

from backend.app.db.database import SessionLocal
from backend.app.db.models import Email
from backend.app.intelligence.intelligence_service import process_email_intelligence
from backend.app.agents.graph import agent_graph

logger = logging.getLogger("agent_service")

def run_agent(email_id: int) -> Dict[str, Any]:
    """
    Executes the autonomous agent workflow on an email.
    Runs the classification pre-filter engine first, constructs the graph state,
    invokes the ReAct graph, and parses outputs.
    """
    db: Session = SessionLocal()
    try:
        # 1. Fetch email
        email = db.query(Email).filter(Email.id == email_id).first()
        if not email:
            logger.error(f"Email ID {email_id} not found.")
            raise ValueError(f"Email ID {email_id} not found.")

        # 2. Run/Retrieve Intelligence Layer classification
        logger.info(f"Ensuring intelligence checks exist for email {email_id}...")
        intelligence_result = process_email_intelligence(db, email_id)
        
        # Reload email to reflect classification fields
        db.refresh(email)
        
        # Parse classification raw entities dict
        entities = {}
        if email.raw_entities:
            try:
                entities = json.loads(email.raw_entities)
            except Exception:
                pass

        # 3. Construct Initial Graph State
        initial_state = {
            "email_id": email_id,
            "email": {
                "id": email.id,
                "message_id": email.message_id,
                "sender": email.sender,
                "subject": email.subject,
                "body": email.body,
                "timestamp": email.timestamp.isoformat() if email.timestamp else None
            },
            "classification": {
                "category": email.category,
                "urgency": email.urgency,
                "confidence": email.confidence,
                "requires_human": email.requires_human,
                "sentiment_score": email.sentiment_score,
                "suggested_reply": intelligence_result.classification.suggested_reply,
                "detected_entities": intelligence_result.classification.entities
            },
            "rag_context": [
                {
                    "source": chunk["source"],
                    "section": chunk["section"],
                    "content": chunk["content"]
                } for chunk in intelligence_result.classification.suggested_reply and [] or [] # loaded dynamically in initialize_state
            ],
            "thoughts": [],
            "actions": [],
            "observations": [],
            "draft_reply": None,
            "escalation_reason": None,
            "requires_human": False,
            "final_action": None,
            "loop_count": 0
        }

        # 4. Invoke Compiled Graph
        logger.info(f"Invoking compiled LangGraph for email ID {email_id}...")
        final_state = agent_graph.invoke(initial_state)
        
        # 5. Format Reasoning Trace for presentation/API response
        reasoning_trace = []
        thoughts = final_state.get("thoughts") or []
        actions = final_state.get("actions") or []
        observations = final_state.get("observations") or []
        
        # Group step traces
        for index in range(len(thoughts)):
            step_action = actions[index] if index < len(actions) else "None"
            step_obs = observations[index] if index < len(observations) else "None"
            reasoning_trace.append({
                "step": index + 1,
                "thought": thoughts[index],
                "action": step_action,
                "observation": step_obs
            })

        logger.info(f"Agent finished. Final Action={final_state.get('final_action')}, Requires Human={final_state.get('requires_human')}")
        
        return {
            "email_id": email_id,
            "final_action": final_state.get("final_action"),
            "requires_human": final_state.get("requires_human", False),
            "draft_reply": final_state.get("draft_reply"),
            "escalation_reason": final_state.get("escalation_reason"),
            "reasoning_trace": reasoning_trace
        }
    finally:
        db.close()
