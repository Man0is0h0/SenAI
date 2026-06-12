from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import List, Optional, Dict, Any
from decimal import Decimal
from backend.app.db.models import ContactStatus, ThreadStatus, EmailStatus, ActionType

# ----------------- CONTACT SCHEMAS -----------------
class ContactBase(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    company: Optional[str] = None
    status: ContactStatus = ContactStatus.Active
    account_value: Decimal = Field(default=Decimal("0.00"), max_digits=12, decimal_places=2)
    churn_risk_score: float = Field(default=0.00, ge=0.0, le=1.0)

class ContactCreate(ContactBase):
    pass

class ContactUpdate(BaseModel):
    name: Optional[str] = None
    company: Optional[str] = None
    status: Optional[ContactStatus] = None
    account_value: Optional[Decimal] = None
    churn_risk_score: Optional[float] = None
    last_contact_at: Optional[datetime] = None

class ContactResponse(ContactBase):
    id: int
    created_at: datetime
    last_contact_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# ----------------- THREAD SCHEMAS -----------------
class ThreadBase(BaseModel):
    thread_id: str
    subject: Optional[str] = None
    sender_email: EmailStr
    status: ThreadStatus = ThreadStatus.Open
    assigned_to: Optional[str] = None

class ThreadCreate(ThreadBase):
    pass

class ThreadUpdate(BaseModel):
    subject: Optional[str] = None
    status: Optional[ThreadStatus] = None
    assigned_to: Optional[str] = None

class ThreadResponse(ThreadBase):
    id: int
    first_seen_at: datetime
    last_updated_at: datetime

    class Config:
        from_attributes = True


# ----------------- EMAIL SCHEMAS -----------------
class EmailBase(BaseModel):
    thread_id: str
    message_id: str
    sender: str
    subject: Optional[str] = None
    body: Optional[str] = None
    timestamp: datetime
    sentiment_score: Optional[float] = None
    category: Optional[str] = None
    urgency: Optional[str] = None
    requires_human: bool = False
    confidence: Optional[float] = None
    raw_entities: Optional[Dict[str, Any]] = None
    status: EmailStatus = EmailStatus.Received

class EmailCreate(EmailBase):
    pass

class EmailUpdate(BaseModel):
    sentiment_score: Optional[float] = None
    category: Optional[str] = None
    urgency: Optional[str] = None
    requires_human: Optional[bool] = None
    confidence: Optional[float] = None
    raw_entities: Optional[Dict[str, Any]] = None
    status: Optional[EmailStatus] = None

class EmailResponse(EmailBase):
    id: int

    class Config:
        from_attributes = True


# ----------------- ACTION SCHEMAS -----------------
class ActionBase(BaseModel):
    email_id: int
    agent_reasoning_log: Optional[str] = None
    action_type: ActionType
    proposed_content: Optional[str] = None
    is_approved: bool = False
    approved_by: Optional[str] = None
    executed_at: Optional[datetime] = None

class ActionCreate(ActionBase):
    pass

class ActionUpdate(BaseModel):
    agent_reasoning_log: Optional[str] = None
    proposed_content: Optional[str] = None
    is_approved: Optional[bool] = None
    approved_by: Optional[str] = None
    executed_at: Optional[datetime] = None

class ActionResponse(ActionBase):
    id: int

    class Config:
        from_attributes = True


# ----------------- KNOWLEDGE CHUNK SCHEMAS -----------------
class KnowledgeChunkBase(BaseModel):
    source_doc: str
    chunk_text: str

class KnowledgeChunkCreate(KnowledgeChunkBase):
    embedding: List[float]

class KnowledgeChunkResponse(KnowledgeChunkBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# ----------------- API INGEST PAYLOAD -----------------
class EmailIngestPayload(BaseModel):
    message_id: str = Field(..., description="Unique message identifier")
    sender: str = Field(..., description="Email sender address")
    subject: str = Field(default="", description="Subject line of the email")
    body: str = Field(default="", description="Email body content")
    timestamp: datetime = Field(..., description="ISO timestamp")
    thread_id: str = Field(..., description="Associated thread ID")
