import logging
from typing import Dict, List, Callable, Any
from pydantic import BaseModel, Field
from datetime import datetime

logger = logging.getLogger("event_bus")

# ----------------- EVENT DEFINITIONS -----------------
class BaseEvent(BaseModel):
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class EmailIngested(BaseEvent):
    email_id: int
    message_id: str
    thread_id: str
    sender: str
    subject: str


class ClassificationCompleted(BaseEvent):
    email_id: int
    thread_id: str
    sender: str
    category: str
    urgency: str
    sentiment_score: float
    confidence: float
    requires_human: bool


class SentimentUpdated(BaseEvent):
    sender: str
    sentiment_score: float
    moving_average: float
    is_deteriorated: bool


class AgentActionCreated(BaseEvent):
    action_id: int
    email_id: int
    action_type: str
    proposed_content: str
    requires_approval: bool


class EscalationTriggered(BaseEvent):
    email_id: int
    thread_id: str
    reason: str
    urgency: str


class ReplyApproved(BaseEvent):
    action_id: int
    email_id: int
    approved_by: str
    content: str


# ----------------- EVENT BUS ORCHESTRATOR -----------------
class EventBus:
    def __init__(self):
        # Maps event type names to lists of subscriber callbacks
        self._subscribers: Dict[str, List[Callable[[Any], None]]] = {}

    def subscribe(self, event_cls: type, callback: Callable[[Any], None]):
        """Registers a callback subscriber for a specific event type."""
        event_name = event_cls.__name__
        if event_name not in self._subscribers:
            self._subscribers[event_name] = []
        self._subscribers[event_name].append(callback)
        logger.info(f"Subscribed callback {callback.__name__} to event {event_name}")

    def publish(self, event: BaseEvent):
        """Dispatches an event instance to all registered subscriber callbacks."""
        event_name = event.__class__.__name__
        logger.info(f"Publishing event {event_name}: {event.model_dump()}")
        
        # Publish to local in-process subscribers
        if event_name in self._subscribers:
            for callback in self._subscribers[event_name]:
                try:
                    callback(event)
                except Exception as err:
                    logger.error(
                        f"Error in subscriber {callback.__name__} processing {event_name}: {err}"
                    )

        # Cross-process hook: Publish to Redis pub/sub channel
        from backend.app.core.redis_client import publish_event
        publish_event(channel="crm_events", event_type=event_name, payload=event.model_dump())


# Shared global Event Bus instance
event_bus = EventBus()
