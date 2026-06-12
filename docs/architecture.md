# Technical Architecture Documentation: CRM Intelligence Platform

This document provides a comprehensive technical blueprint of the AI-powered CRM Intelligence Platform, including design patterns, component relationships, event architectures, data flows, and autonomous agent systems.

---

## 1. System Overview

The CRM Intelligence Platform is architected as a **Modular Monolith** designed for high throughput, low latency, and absolute safety. The platform combines heuristics, semantic vector search, LLM-based classification, and graph-based autonomous agents into a structured pipeline.

### Architectural Pillars
1. **Separation of Concerns**: Decoupled ingestion, intelligence, and execution layers.
2. **Reliability & Auditability**: Persistent relational and vector storage with a detailed audit log for all agent decisions.
3. **Safety First**: A hard-coded Heuristics Pre-Filter and a human-in-the-loop (HITL) gate wrapper around the autonomous agent.
4. **Real-time Synchronization**: Pub/Sub internal event distribution broadcasting instantly to clients via WebSockets.

---

## 2. Component Diagram

The following diagram illustrates the relationship between the client dashboard, FastAPI API router, Redis message broker, intelligence pipelines, LangGraph autonomous agent, and the persistence layers.

```mermaid
graph TD
    subgraph Frontend [Next.js 15 Client Dashboard]
        NextJS[Next.js App Router]
        Recharts[Recharts Analytics Engine]
        ReactQuery[React Query Cache Manager]
        WSClient[useWebSocket React Hook]
    end

    subgraph Backend [FastAPI Application Gateway]
        MainAPI[FastAPI Router /api]
        WSManager[WebSocket Registry /ws/events]
        EventBusBroker[Internal Event Bus Broker]
    end

    subgraph Intelligence [Multi-Layer Intelligence Engine]
        Heuristics[Layer 1: Security & Compliance Heuristics]
        RAGRetriever[Layer 2: Local pgvector Retriever]
        LLMClassifier[Layer 3: Gemini Classifier]
        SentimentAnalyzer[Layer 4: Sentiment Analytics]
    end

    subgraph AgentSpace [LangGraph Autonomous Agent]
        LangGraphAgent[LangGraph ReAct Stepper]
        AgentTools[Agent Tools Registry]
    end

    subgraph Cache_Queue [Message Broker & Queue]
        RedisQueue[Redis Job Queue]
    end

    subgraph Database [Persistence Layer]
        RelationalDB[(PostgreSQL Relational Schema)]
        VectorDB[(PostgreSQL pgvector Vector Store)]
    end

    NextJS <-->|HTTP REST / JSON| MainAPI
    NextJS <-->|WebSockets Feed| WSManager
    MainAPI -->|Ingest Payload| EventBusBroker
    EventBusBroker -->|Enqueue Task| RedisQueue
    RedisQueue -->|Dequeue & Process| MultiLayerEngine[Multi-Layer Intelligence Engine]
    
    Heuristics --> RAGRetriever
    RAGRetriever -->|Vector Match| VectorDB
    RAGRetriever --> LLMClassifier
    LLMClassifier --> SentimentAnalyzer
    SentimentAnalyzer -->|Save State| RelationalDB
    SentimentAnalyzer -->|Publish Event| EventBusBroker
    
    EventBusBroker -->|Trigger Agent| LangGraphAgent
    LangGraphAgent <-->|ReAct Loop| AgentTools
    AgentTools -->|SQL Query| RelationalDB
    AgentTools -->|Vector Query| VectorDB
    LangGraphAgent -->|Final Output & Draft| EventBusBroker
    EventBusBroker -->|Publish Real-Time Updates| WSManager
```

---

## 3. Ingestion & Multi-Layer Data Flow

Every email ingested by the platform goes through a structured, 4-layer intelligence pipeline before the autonomous agent is triggered. This ensures that the agent works with pre-grounded, categorized, and cleaned contexts.

```mermaid
sequenceDiagram
    participant Client as Client Dashboard
    participant API as Ingestion API
    participant DB as PostgreSQL DB
    participant Heuristics as L1: Heuristics
    participant RAG as L2: pgvector RAG
    participant Classifier as L3: LLM Classifier
    participant Sentiment as L4: Sentiment Engine
    participant Agent as LangGraph Agent

    Client->>API: POST /api/ingest
    API->>DB: Check Message ID (Deduplication)
    API->>DB: Link / Create Contact & Thread
    API->>Heuristics: Run Pattern Matching Checks
    Heuristics-->>API: Compliance, Security Flags & Initial Priority
    
    Note over API,DB: If Security Threat detected, Auto-Reply is disabled immediately
    
    API->>RAG: Retrieve Top K Chunks for email body + subject
    RAG->>DB: Cosine Similarity Vector Search
    DB-->>RAG: Matched Document Segments & Similarity Scores
    RAG-->>API: Grounding Context List
    
    API->>Classifier: Classify Email (Body + Thread History + RAG Context)
    Classifier-->>API: Category, Urgency, Confidence, Key Entities
    
    API->>Sentiment: Analyze raw sentiment & calculate rolling average
    Sentiment->>DB: Update Contact Churn Score & Save email classification metrics
    
    API->>Agent: Spawn Agent Execution (Background Job)
    Agent-->>Client: Broadcast Ingested & Classified Events via WS
```

---

## 4. LangGraph Autonomous Agent Loop

The autonomous agent is designed using a **ReAct (Reasoning and Action)** framework compiled via **LangGraph**. The state is passed across nodes, and the agent iterates through a thinking loop until a final action is decided or the 6-loop safety limit is breached.

```mermaid
graph TD
    START[Initialize State] --> Reason[Reason Node: Decides Thought & Action]
    Reason --> Decision{final_action exists OR loop >= 6?}
    
    Decision -->|No| ToolNode[Tool Node: Executes Tool]
    ToolNode --> ObsNode[Observation Node: Update State & Increment Loop Counter]
    ObsNode --> Reason
    
    Decision -->|Yes| Finalize[Finalize Node: Evaluate HITL Safeguards]
    Finalize --> HITLCheck{Requires Human Review?}
    
    HITLCheck -->|Yes| QueueEscalate[Route to Pending Approval Queue]
    HITLCheck -->|No| SendAuto[Dispatch Approved Auto-Reply]
    
    QueueEscalate --> END[End Node]
    SendAuto --> END
```

### Supported Business Tools
* **`search_knowledge_base`**: Executes cosine similarity matching against the `knowledge_chunks` table using `all-MiniLM-L6-v2`.
* **`get_thread_history`**: Loads all historical email exchanges in the active thread.
* **`get_contact_profile`**: Pulls customer status, life-time value, and active churn risk scores.
* **`check_account_status`**: Queries database billing parameters for active subscription tiers, pricing packages, and outage-breached accounts.
* **`draft_reply`**: Generates a reply grounded in policy documents and historical thread context.
* **`escalate_to_human`**: Marks the email as requiring manual review and logs a detailed reason.
* **`create_internal_ticket`**: Log operations tasks for compliance, engineering, or billing teams.
* **`flag_for_legal`**: Puts a legal hold on a contact or thread.
* **`scrape_public_sentiment`**: Scrapes external reviews ( Trustpilot, G2) to evaluate brand sentiment.

---

## 5. Retrieval-Augmented Generation (RAG) Workflow

The RAG subsystem ensures that all answers generated by the platform are grounded in verified enterprise policy documents.

```mermaid
flowchart LR
    subgraph Ingestion_Phase [Ingestion & Indexing]
        Doc[Markdown Policy Docs] --> Splitter[Recursive Chunker]
        Splitter --> Embedder[Sentence-Transformers Encoder]
        Embedder --> VectorInsert[PostgreSQL Vector Column]
    end

    subgraph Retrieval_Phase [Runtime Query]
        Email[Inbound Email] --> Retrieve[RAG Retriever]
        Retrieve --> QueryEmbed[Sentence-Transformers Encoder]
        QueryEmbed --> Search[pgvector Cosine Similarity Search]
        Search --> Context[Retrieve Top 3 Chunks]
        Context --> LLMPrompt[Injected into LLM/Agent Context]
    end
```

### Grounding Policies
* **`pricing_policy.md`**: Mid-cycle upgrade and pro-rata credit calculation guides.
* **`refund_policy.md`**: SaaS refunds thresholds, limits, and coupon credit provisions.
* **`sla_policy.md`**: Service Level Agreement commitments, outage credits, and incident timelines.
* **`api_docs.md`**: Rate-limit tables, endpoint specs, and integration credentials support.
* **`compliance_faq.md`**: GDPR request procedures, HIPAA data handling, and privacy standards.
* **`escalation_matrix.md`**: Operational hierarchy, response SLA tiers, and contact points.

---

## 6. Event Bus & Pub/Sub Architecture

The application implements an internal Event Bus powered by Redis Pub/Sub to coordinate async background tasks and real-time updates.

```mermaid
graph TD
    Publishers[Publishers: API / Intelligence / Agent] -->|Publish Event| EventBus[Event Bus Broker]
    EventBus -->|Distribute| Router{Event Router}
    
    Router -->|EmailIngested| DbSync[Database Synchronization Handler]
    Router -->|ClassificationCompleted| LogHandler[Audit Log Logger]
    Router -->|AgentActionCreated| WSBroadcaster[WebSocket Broadcaster]
    Router -->|EscalationTriggered| NotificationEngine[Internal Slack/Jira Ticketing]
    Router -->|ReplyApproved| MailSender[SMTP Dispatcher]

    WSBroadcaster -->|Send JSON| WebSocketClients((Active Web Browsers))
```

---

## 7. WebSocket Real-Time Architecture

The WebSocket registry maintains active connections in memory and broadcasts real-time operations telemetry asynchronously.

```mermaid
sequenceDiagram
    participant Browser as Client Browser
    participant WSManager as WebSocket Connection Manager
    participant Bus as Event Bus Broker
    participant Worker as Background Worker

    Browser->>WSManager: Connect ws://localhost:8000/ws/events
    WSManager-->>Browser: Connection Established (🔴 Disconnected -> 🟢 Connected)
    
    Worker->>Bus: Publish Event (e.g. AgentActionCreated)
    Bus->>WSManager: Intercept Event
    WSManager->>Browser: Send Event Payload (JSON format)
    Note over Browser: React state updates; triggers cache refresh via React Query
```

---

## 8. Human-in-the-Loop (HITL) Workflow

High-risk emails are halted at the HITL safety gate. No automated emails are sent without explicit approval if any of the safety triggers are met.

```mermaid
flowchart TD
    Inbound[Evaluate Email] --> CheckVIP{Is Contact a VIP?}
    Inbound --> CheckRisk{Is Churn Risk >= 40%?}
    Inbound --> CheckCategory{Is Category Security or Legal?}
    Inbound --> CheckConf{Is Classification Confidence < 70%?}
    
    CheckVIP -->|Yes| FlagHITL[Set requires_human = True]
    CheckRisk -->|Yes| FlagHITL
    CheckCategory -->|Yes| FlagHITL
    CheckConf -->|Yes| FlagHITL
    
    FlagHITL --> LockAutoReply[Disable Auto-Reply Dispatch]
    LockAutoReply --> RouteToQueue[Add to Pending Dashboard Queue]
    
    RouteToQueue --> SupervisorAction{Supervisor Action}
    SupervisorAction -->|Approve & Send| SendReply[Send Draft Response to Customer]
    SupervisorAction -->|Edit Draft| ModifyReply[Update Draft Content]
    SupervisorAction -->|Escalate / Reject| EscalateTicket[Forward to Senior Tier / Close]

    ModifyReply --> SendReply
```
