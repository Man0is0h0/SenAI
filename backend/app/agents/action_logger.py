import json
import logging
from sqlalchemy.orm import Session
from datetime import datetime

from backend.app.db.models import Action, ActionType

logger = logging.getLogger("action_logger")

def persist_agent_action(
    db: Session,
    email_id: int,
    action_type_str: str,
    thoughts: list,
    actions: list,
    observations: list,
    proposed_content: str = None,
    is_approved: bool = False
) -> int:
    """
    Serializes thoughts, actions, and observations into a JSON log,
    and commits a new Action record to the database actions table.
    """
    # Map raw string to database Enum type
    mapped_type = ActionType.IGNORED
    if not action_type_str:
        type_upper = "IGNORED"
    else:
        type_upper = action_type_str.upper()
    
    if "AUTO-REPLY" in type_upper or "REPLY" in type_upper:
        mapped_type = ActionType.AUTO_REPLY
    elif "ESCALATE" in type_upper:
        mapped_type = ActionType.ESCALATE
    elif "LEGAL" in type_upper:
        mapped_type = ActionType.LEGAL_FLAG
    elif "TICKET" in type_upper:
        mapped_type = ActionType.TICKET_CREATED
        
    # Serialize thoughts list, actions, and observations
    reasoning_log = {
        "thoughts": thoughts,
        "actions": actions,
        "observations": observations,
        "serialized_at": datetime.utcnow().isoformat()
    }
    
    try:
        new_action = Action(
            email_id=email_id,
            agent_reasoning_log=json.dumps(reasoning_log),
            action_type=mapped_type,
            proposed_content=proposed_content,
            is_approved=is_approved,
            executed_at=datetime.utcnow() if is_approved else None
        )
        db.add(new_action)
        db.commit()
        db.refresh(new_action)
        logger.info(f"Logged agent action {mapped_type.value} for email ID {email_id} (Action ID {new_action.id})")
        
        # Publish event to trigger real-time WebSocket updates for live feed
        from backend.app.core.events import event_bus, AgentActionCreated
        try:
            event_bus.publish(
                AgentActionCreated(
                    action_id=new_action.id,
                    email_id=email_id,
                    action_type=mapped_type.value,
                    proposed_content=proposed_content or "",
                    requires_approval=not is_approved
                )
            )
        except Exception as e_pub:
            logger.error(f"Failed to publish AgentActionCreated event: {e_pub}")

        return new_action.id
    except Exception as err:
        db.rollback()
        logger.error(f"Failed to write agent action log to database: {err}")
        return 0
