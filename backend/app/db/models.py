import enum
import json
import numpy as np
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Enum,
    Numeric,
    TypeDecorator,
    LargeBinary,
    Index,
    func
)
from sqlalchemy.orm import relationship
from backend.app.db.database import Base

# Custom Hybrid Vector Type supporting pgvector on Postgres and Binary BLOB on SQLite
class VectorType(TypeDecorator):
    impl = LargeBinary
    cache_ok = True

    def __init__(self, dimensions=384):
        super().__init__()
        self.dimensions = dimensions

    def load_dialect_impl(self, dialect):
        if dialect.name == "postgresql":
            try:
                from pgvector.sqlalchemy import Vector
                return dialect.type_descriptor(Vector(self.dimensions))
            except ImportError:
                pass
        return dialect.type_descriptor(LargeBinary())

    def process_bind_param(self, value, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value
        # For SQLite fallback, serialize numeric list/array into raw float32 bytes
        if isinstance(value, list):
            value = np.array(value, dtype=np.float32)
        elif isinstance(value, np.ndarray):
            value = value.astype(np.float32)
        return value.tobytes()

    def process_result_value(self, value, dialect):
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value
        # For SQLite fallback, deserialize float32 bytes back to python float list
        return np.frombuffer(value, dtype=np.float32).tolist()


# Enums definitions
class ContactStatus(str, enum.Enum):
    VIP = "VIP"
    Blocked = "Blocked"
    Active = "Active"
    Churned = "Churned"


class ThreadStatus(str, enum.Enum):
    Open = "Open"
    Resolved = "Resolved"
    Escalated = "Escalated"
    Ignored = "Ignored"


class EmailStatus(str, enum.Enum):
    Received = "Received"
    Processing = "Processing"
    Replied = "Replied"
    Escalated = "Escalated"
    Ignored = "Ignored"


class ActionType(str, enum.Enum):
    AUTO_REPLY = "Auto-Reply"
    ESCALATE = "Escalate"
    LEGAL_FLAG = "Legal-Flag"
    TICKET_CREATED = "Ticket-Created"
    IGNORED = "Ignored"


# SQLAlchemy Models
class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    name = Column(String(255))
    company = Column(String(255))
    status = Column(Enum(ContactStatus), default=ContactStatus.Active, nullable=False)
    account_value = Column(Numeric(12, 2), default=0.00)
    churn_risk_score = Column(Float, default=0.00)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_contact_at = Column(DateTime(timezone=True))

    threads = relationship("Thread", back_populates="contact", cascade="all, delete-orphan")


class Thread(Base):
    __tablename__ = "threads"

    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(String(100), unique=True, index=True, nullable=False)
    subject = Column(String(512))
    sender_email = Column(String(255), ForeignKey("contacts.email", ondelete="CASCADE"), nullable=False)
    first_seen_at = Column(DateTime(timezone=True), server_default=func.now())
    last_updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    status = Column(Enum(ThreadStatus), default=ThreadStatus.Open, nullable=False)
    assigned_to = Column(String(255))

    contact = relationship("Contact", back_populates="threads")
    emails = relationship("Email", back_populates="thread_relation", cascade="all, delete-orphan")


class Email(Base):
    __tablename__ = "emails"

    id = Column(Integer, primary_key=True, index=True)
    thread_id = Column(String(100), ForeignKey("threads.thread_id", ondelete="CASCADE"), nullable=False)
    message_id = Column(String(255), unique=True, index=True, nullable=False)
    sender = Column(String(255), nullable=False)
    subject = Column(String(512))
    body = Column(Text)
    timestamp = Column(DateTime(timezone=True), nullable=False)
    sentiment_score = Column(Float)
    category = Column(String(100))
    urgency = Column(String(50))  # E.g. 'Critical', 'High', 'Medium', 'Low'
    requires_human = Column(Boolean, default=False)
    confidence = Column(Float)
    raw_entities = Column(Text)  # Stored as JSON string
    status = Column(Enum(EmailStatus), default=EmailStatus.Received, nullable=False)

    thread_relation = relationship("Thread", back_populates="emails")
    actions = relationship("Action", back_populates="email", cascade="all, delete-orphan")


class Action(Base):
    __tablename__ = "actions"

    id = Column(Integer, primary_key=True, index=True)
    email_id = Column(Integer, ForeignKey("emails.id", ondelete="CASCADE"), nullable=False)
    agent_reasoning_log = Column(Text)  # Stored as JSON or text trace
    action_type = Column(Enum(ActionType), nullable=False)
    proposed_content = Column(Text)
    is_approved = Column(Boolean, default=False)
    approved_by = Column(String(255))
    executed_at = Column(DateTime(timezone=True))

    email = relationship("Email", back_populates="actions")


class KnowledgeChunk(Base):
    __tablename__ = "knowledge_chunks"

    id = Column(Integer, primary_key=True, index=True)
    source_doc = Column(String(255), nullable=False)
    section = Column(String(255))
    chunk_text = Column(Text, nullable=False)
    embedding = Column(VectorType(384), nullable=False)  # 384 dimensions matching all-MiniLM-L6-v2
    chunk_metadata = Column(Text)  # JSON serialized metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class WebIntelligenceCache(Base):
    __tablename__ = "web_intelligence_cache"

    id = Column(Integer, primary_key=True, index=True)
    source_url = Column(String(1024), nullable=False)
    target_entity = Column(String(255), nullable=False)
    scraped_data = Column(Text, nullable=False)  # JSON representation of scraped data
    scraped_at = Column(DateTime(timezone=True), server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        Index("idx_url_entity", "source_url", "target_entity", unique=True),
    )


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True)
    entity_type = Column(String(100), nullable=False)
    entity_id = Column(String(100), nullable=False)
    action = Column(String(255), nullable=False)
    performed_by = Column(String(255), nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    diff = Column(Text)  # JSON representation of changed fields
