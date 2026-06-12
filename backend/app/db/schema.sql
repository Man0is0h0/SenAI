-- Initialize pgvector extension for vector storage
CREATE EXTENSION IF NOT EXISTS vector;

-- Contacts Table
CREATE TABLE IF NOT EXISTS contacts (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    name VARCHAR(255),
    company VARCHAR(255),
    status VARCHAR(50) NOT NULL DEFAULT 'Active' 
        CHECK (status IN ('VIP', 'Blocked', 'Active', 'Churned')),
    account_value NUMERIC(12, 2) DEFAULT 0.00,
    churn_risk_score REAL DEFAULT 0.00,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_contact_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX IF NOT EXISTS idx_contacts_email ON contacts(email);

-- Threads Table
CREATE TABLE IF NOT EXISTS threads (
    id SERIAL PRIMARY KEY,
    thread_id VARCHAR(100) UNIQUE NOT NULL,
    subject VARCHAR(512),
    sender_email VARCHAR(255) NOT NULL,
    first_seen_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(50) NOT NULL DEFAULT 'Open' 
        CHECK (status IN ('Open', 'Resolved', 'Escalated', 'Ignored')),
    assigned_to VARCHAR(255),
    CONSTRAINT fk_threads_contact FOREIGN KEY (sender_email) REFERENCES contacts(email) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_threads_sender ON threads(sender_email);

-- Emails Table
CREATE TABLE IF NOT EXISTS emails (
    id SERIAL PRIMARY KEY,
    thread_id VARCHAR(100) NOT NULL,
    message_id VARCHAR(255) UNIQUE NOT NULL,
    sender VARCHAR(255) NOT NULL,
    subject VARCHAR(512),
    body TEXT,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    sentiment_score REAL,
    category VARCHAR(100),
    urgency VARCHAR(50) CHECK (urgency IN ('Critical', 'High', 'Medium', 'Low')),
    requires_human BOOLEAN DEFAULT FALSE,
    confidence REAL,
    raw_entities JSONB, -- Postgres JSONB representation
    status VARCHAR(50) NOT NULL DEFAULT 'Received' 
        CHECK (status IN ('Received', 'Processing', 'Replied', 'Escalated', 'Ignored')),
    CONSTRAINT fk_emails_thread FOREIGN KEY (thread_id) REFERENCES threads(thread_id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_emails_thread_id ON emails(thread_id);
CREATE INDEX IF NOT EXISTS idx_emails_message_id ON emails(message_id);
CREATE INDEX IF NOT EXISTS idx_emails_sentiment_score ON emails(sentiment_score);

-- Actions Table
CREATE TABLE IF NOT EXISTS actions (
    id SERIAL PRIMARY KEY,
    email_id INTEGER NOT NULL,
    agent_reasoning_log TEXT,
    action_type VARCHAR(100) NOT NULL 
        CHECK (action_type IN ('Auto-Reply', 'Escalate', 'Legal-Flag', 'Ticket-Created', 'Ignored')),
    proposed_content TEXT,
    is_approved BOOLEAN DEFAULT FALSE,
    approved_by VARCHAR(255),
    executed_at TIMESTAMP WITH TIME ZONE,
    CONSTRAINT fk_actions_email FOREIGN KEY (email_id) REFERENCES emails(id) ON DELETE CASCADE
);

-- Knowledge Chunks Table (RAG Vector Index)
CREATE TABLE IF NOT EXISTS knowledge_chunks (
    id SERIAL PRIMARY KEY,
    source_doc VARCHAR(255) NOT NULL,
    section VARCHAR(255),
    chunk_text TEXT NOT NULL,
    embedding VECTOR(384) NOT NULL, -- 384 dimensions matching all-MiniLM-L6-v2
    chunk_metadata TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Web Intelligence Cache Table
CREATE TABLE IF NOT EXISTS web_intelligence_cache (
    id SERIAL PRIMARY KEY,
    source_url VARCHAR(1024) NOT NULL,
    target_entity VARCHAR(255) NOT NULL,
    scraped_data JSONB NOT NULL,
    scraped_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE UNIQUE INDEX IF NOT EXISTS idx_web_cache_url_entity ON web_intelligence_cache(source_url, target_entity);

-- Audit Log Table
CREATE TABLE IF NOT EXISTS audit_log (
    id SERIAL PRIMARY KEY,
    entity_type VARCHAR(100) NOT NULL,
    entity_id VARCHAR(100) NOT NULL,
    action VARCHAR(255) NOT NULL,
    performed_by VARCHAR(255) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    diff JSONB
);

CREATE INDEX IF NOT EXISTS idx_audit_entity ON audit_log(entity_type, entity_id);
