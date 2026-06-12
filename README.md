# Agentic CRM Operations Center & Real-Time Intelligence Platform

An enterprise-grade, AI-powered Customer Relationship Management (CRM) Operations Center. The system is designed to autonomously ingest, analyze, ground, and triage high-volume customer emails. It implements a multi-layer intelligence engine, vector-based Retrieval-Augmented Generation (RAG), a ReAct-style LangGraph autonomous agent, real-time WebSocket updates, and an interactive Next.js 15 dashboard.

---

## Overview

The Agentic CRM Operations Center is a technical solution built to automate the processing of inbound enterprise communications. By leveraging a structured multi-layer intelligence engine, local vector embeddings, and an autonomous graph-based agent, the platform reduces the workload on support squads while maintaining strict corporate compliance and security.

---

## Problem Statement

Enterprise customer service organizations face significant challenges when managing inbound communications at scale:
1. **Response Delays**: High volume leads to delayed responses, directly impacting SLAs.
2. **Hallucinations in Auto-Replies**: Generic LLMs lack grounding, leading to incorrect policy quotes (e.g., refund policies, pricing credits).
3. **Security & Regulatory Risk**: Emails containing ransomware threats, GDPR data erasure demands, or legal warnings require immediate isolation, but often get standard auto-replies.
4. **Lack of Reasoning Transparency**: Support teams cannot trust autonomous agents if they cannot inspect the steps (thoughts, actions, observations) taken to resolve a request.

This platform solves these challenges by implementing heuristic pre-filtering, policy-grounded vector RAG, a visible agent reasoning trace, and a strict Human-in-the-Loop (HITL) gate for VIP or high-risk scenarios.

---

## Solution Architecture

The system uses a decoupled, event-driven architecture designed to process inbound emails through successive layers of analysis before dispatching agent actions.

```mermaid
graph TD
    EmailInbound[Inbound Customer Email] -->|Ingested via POST /api/ingest| IngestionPipeline[Ingestion Pipeline & Deduplication]
    IngestionPipeline -->|Publish Event| EventBus[Event Bus Broker]
    EventBus -->|Trigger Processing| MultiLayerEngine[Multi-Layer Intelligence Engine]
    
    subgraph MultiLayerEngine [Multi-Layer Intelligence Engine]
        L1Heuristics[Layer 1: Security & Compliance Heuristics] -->|Flag Threats / Urgent| L2RAG[Layer 2: Local Vector RAG Retrieval]
        L2RAG -->|Ground Context| L3Classifier[Layer 3: LLM Classification & Entities]
        L3Classifier -->|Sentiment Trend| L4Sentiment[Layer 4: Sentiment deterioration & Churn score]
    end

    MultiLayerEngine -->|Classified Event| LangGraphAgent[LangGraph Autonomous Agent]
    
    subgraph LangGraphAgent [LangGraph Autonomous Agent]
        ReActLoop[ReAct Stepper Loop] <-->|Tool Execution| AgentTools[Agent Tools registry]
        AgentTools -->|Search manual| DBVector[PostgreSQL pgvector / SQLite BLOB]
        AgentTools -->|Sentiment checks| Scraper[Web Scraper: G2 / Trustpilot]
        ReActLoop -->|Evaluate Rules| HITL[HITL Gate: Legal / Risk checks]
    end

    LangGraphAgent -->|Broadcast Updates| WebSockets[WebSocket /ws/events Broker]
    WebSockets -->|Instant Refresh| NextJS[Next.js 15 Operations Dashboard]
    
    HITL -->|Requires Human = True| HumanQueue[Supervisor Action Queue]
    HITL -->|Requires Human = False| AutoReply[Auto-Reply Despatch]
```

---

## Tool Justification & Comparative Analysis

Choosing the right technology stack is critical for scalability, maintainability, and developer experience. Below is a detailed breakdown of the technical decisions made for this platform, along with comparisons to popular alternatives.

### 1. Framework: FastAPI vs. Django vs. Express (Node.js)
* **Chosen**: **FastAPI**
* **Comparison**:
  | Metric / Feature | FastAPI | Django | Express (Node.js) |
  | :--- | :--- | :--- | :--- |
  | **Performance** | Extremely High (Asynchronous ASGI) | Medium (Synchronous WSGI by default) | High (Asynchronous Event Loop) |
  | **Type Safety** | Native (via Pydantic) | Manual / Optional annotations | Third-party (TypeScript required) |
  | **AI/ML Integration** | Seamless (Python Ecosystem) | Seamless (Python Ecosystem) | Complex (Requires child processes/IPC) |
  | **Docs Generation** | Automatic (OpenAPI / Swagger UI) | Requires third-party libraries | Manual / JSDoc / Swagger |
* **Justification**: FastAPI allows us to build an asynchronous gateway that handles long-lived WebSocket connections and webhook requests concurrently. Because we depend heavily on Python-based AI frameworks (LangGraph, Sentence-Transformers), node-based frameworks like Express would require spinning up slow inter-process communication channels. Django's synchronous nature makes it prone to connection blocking when executing deep LLM chain networks, whereas FastAPI's ASGI support handles concurrent requests with low latency.

### 2. Frontend: Next.js 15 (App Router) vs. SPA (Vite + React)
* **Chosen**: **Next.js 15 (App Router)**
* **Comparison**:
  | Metric / Feature | Next.js 15 App Router | Vite + React SPA |
  | :--- | :--- | :--- |
  | **Rendering Model** | Server-Side Rendering (SSR) & Streaming | Client-Side Rendering (CSR) only |
  | **Layout Loading** | Nested layouts with zero shift | Client-side routing, manual loader states |
  | **Build Caching** | Advanced routing and page compilation caching | Standard asset bundling |
  | **Integration** | Built-in Server Actions, unified API routes | Requires separate server and client builds |
* **Justification**: Next.js 15 allows us to deliver a highly interactive, responsive operations dashboard. By using Server-Side Rendering, we eliminate the initial white-screen layout shifts common in single-page applications (SPAs) built with Vite. Next.js's native layout structure allows us to lock the dashboard to the viewport using a nested client layout (`ClientLayout.tsx`) while allowing internal scroll zones to scroll independently.

### 3. Database & Vectors: PostgreSQL + `pgvector` vs. Specialized Vector DB (ChromaDB / Pinecone)
* **Chosen**: **PostgreSQL with `pgvector`** (with SQLite BLOB local development fallback)
* **Comparison**:
  | Metric / Feature | Postgres + `pgvector` | Specialized Vector DBs (Chroma/Pinecone) |
  | :--- | :--- | :--- |
  | **Data Cohesion** | Single DB for relational tables & vectors | Separate databases for relational & vector data |
  | **Transactions** | ACID Compliant (Atomic relational + vector write) | Eventual consistency, no single-transaction guarantee |
  | **Operational Overhead**| Very Low (Single Postgres instance to maintain) | High (Requires managing two separate server runtimes) |
  | **Hybrid Queries** | High (Single `JOIN` query filtering tags and vectors) | Complex (Requires fetching IDs from vector DB, then querying SQL) |
* **Justification**: Operating separate databases for customer data and policy documents creates sync issues. If an email is deleted, vector entries must be updated manually. By using PostgreSQL with `pgvector`, we keep everything in a single, ACID-compliant database. We can query email categories, customer VIP tags, and perform vector similarity searches in a single SQL operation.

### 4. Agent Architecture: LangGraph vs. LangChain Chains vs. CrewAI
* **Chosen**: **LangGraph**
* **Comparison**:
  | Metric / Feature | LangGraph | LangChain Sequential Chains | CrewAI |
  | :--- | :--- | :--- | :--- |
  | **Control Flow** | State charts (Supports loops and cycles) | Linear pipeline (A -> B -> C only) | Actor-based multi-agent hierarchy |
  | **State Management** | Centralized, thread-safe memory state | Step-to-step variable passing | Shared blackboard state |
  | **Human-In-The-Loop** | Native checkpointing (interrupt/resume) | Manual execution breaks required | Hardcoded approval gates |
  | **Predictability** | High (Deterministic graph edges) | High (Linear flow) | Low (Agents might chat indefinitely) |
* **Justification**: Inbound customer triage requires complex reasoning. An agent needs to search a knowledge base, check account status, draft a response, and decide if it needs human review. If a tool fails, the agent must be able to retry (looping back). Sequential frameworks like standard LangChain cannot represent these cyclical paths cleanly. CrewAI is too unpredictable, often creating "chat loops" between agents. LangGraph provides the perfect balance: a structured, developer-defined state-machine graph combined with flexible LLM reasoning nodes.

### 5. Task Queue & Events: Redis Queue vs. RabbitMQ + Celery
* **Chosen**: **Redis Queue & Event Bus**
* **Comparison**:
  | Metric / Feature | Redis Queue | RabbitMQ + Celery |
  | :--- | :--- | :--- |
  | **Configuration** | Near-zero configuration, lightweight | High overhead (requires configuring broker and backend) |
  | **Dual Capability** | Caching, Pub/Sub, Queueing | Queueing only (Requires adding Redis for caching anyway) |
  | **Memory Footprint** | Low (<15MB baseline memory) | High (requires Celery beat, workers, and broker) |
* **Justification**: Redis serves three critical roles in our platform: a background job queue to decouple HTTP requests from heavy AI models, an internal Event Bus for system-wide notifications, and a WebSocket broker. Celery with RabbitMQ introduces significant system complexity, configuration bloat, and resource usage, which is unnecessary for our operational scale.

---

## Key Features

### Email Intelligence
- **Heuristic Pre-Filter**: Synchronous sub-10ms pattern matcher checking for spam, GDPR compliance tags, cease-and-desist warnings, and ransomware indicators.
- **LLM Classification**: Multi-dimensional analysis evaluating customer categories, priority levels, and extracting key entities (currencies, ticket numbers, order references).
- **Sentiment Deterioration**: Evaluates raw sentiment scores and maintains a 5-email rolling average per contact, flagging accounts experiencing 3+ consecutive negative communications.

### RAG
- **Local Vectors Indexing**: Splitting policy documentation (pricing, refunds, SLA, API, compliance, escalations) into semantic chunks, embedded locally using `all-MiniLM-L6-v2` Sentence-Transformers, and searched natively inside PostgreSQL (`pgvector`) or SQLite fallback.

### LangGraph Agent
- **ReAct Timeline**: Formulates multi-step reasoning steps (`Thought -> Action -> Observation`) utilizing 9 registered business tools. Enforces a safety cutoff limit of 6 tool execution loops before automatic supervisor escalation.

### HITL
- **Human-in-the-Loop Safety Gate**: Routes high-risk topics (GDPR deletions, legal threats, security extortion, VIP churn risks with churn risk scores >= 40%, classification confidence < 70%) to a pending approval state, preventing automated replies.

### Analytics
- **Operations Dashboard**: Full summary reporting tracking total email counts, auto-resolved tasks, active security quarantines, and overall user satisfaction trends.

### Real-Time Updates
- **WebSockets Live Feed**: Broadcasts ingestion updates and agent thinking logs immediately to Next.js 15 client dashboard via a root-mounted WebSocket channel.

---

## Database Design

The relational & vector schema consists of the following normalized tables:
1. **`contacts`**: Stores customer email, company status (VIP, Active, Blocked, Churned), account lifetime value, and rolling churn risk scores.
2. **`threads`**: Groups communications by conversation thread, linking to assignees and statuses.
3. **`emails`**: Logs individual email headers, raw body contents, sentiment scores, classification tags, and HITL flags.
4. **`actions`**: Records reasoning steps (thoughts/actions/observations) and proposed draft content logs.
5. **`knowledge_chunks`**: Stores vector embeddings and manual source segments.
6. **`web_intelligence_cache`**: Caches scraped reputation summaries for 6 hours.
7. **`audit_log`**: Saves full audit histories.

---

## Agent Workflow

The lifecycle of an inbound communication flows sequentially as follows:
```
Email Ingestion 
  → Intelligence (Layer 1 Heuristics Pre-Filter) 
  → RAG (Layer 2 Policy Grounding Search) 
  → Classification (Layer 3 LLM Intent Triage)
  → Sentiment Analytics (Layer 4 Deterioration Checks)
  → LangGraph Autonomous Agent (ReAct business tools loop)
  → HITL Safety Gate (Rules evaluation)
  → Action Dispatch (Auto-Reply or Supervisor Triage Queue)
```

---

## API Endpoints

### Ingestion API
- `POST /api/ingest`: Enqueues an inbound email.

### Threads API
- `GET /api/threads`: Lists active threads with search and filters.
- `GET /api/threads/{contact_email}`: Retrieves full message logs, RAG vector context, and agent traces for a client.

### Agent Controllers
- `POST /api/agent/run/{email_id}`: Manually triggers the LangGraph agent run.
- `POST /api/agent/approve/{action_id}`: Approves a drafted response.

### Demo Sandbox
- `POST /api/demo/replay/{scenario_name}`: Triggers one of the 5 predefined seed workflows.

### Real-time events
- `WS /ws/events`: Establish WebSocket stream.

---

## Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js 18+ (for local frontend build)
- Gemini API Key

### Local Installation & Startup

#### 1. Start FastAPI Backend
```bash
# Navigate to backend folder
cd backend

# Create environment config
cp .env.example .env
# Edit .env and supply GEMINI_API_KEY

# Install packages
pip install -r requirements.txt

# Run knowledge base index seeds (creates crm.db SQLite fallback automatically)
python -m scripts.index_knowledge_base

# Start backend server
uvicorn app.main:app --reload --port 8000
```

#### 2. Start Next.js Frontend
```bash
# Navigate to frontend folder
cd ../frontend

# Install dependencies
npm install

# Start development dashboard
npm run dev
```
Open `http://localhost:3000` to access the Operations Center.

---

## Docker Deployment

The platform is fully containerized with Postgres+pgvector, Redis, FastAPI, and Next.js 15:

```bash
# Set environment key on the host
export GEMINI_API_KEY="your_gemini_api_key_here"

# Build and start all services
docker-compose up --build
```
The compose file automatically executes database upgrades, vector indexing seeds, and health check verifications.

---

## Running Tests

Verify the end-to-end multi-layer intelligence, RAG vector searches, and agent ReAct sequences:

```bash
# Run pytest in the backend folder
cd backend
python -m pytest tests/
```

---

## Demo Scenarios

1. **Alice Pricing**: Tests pricing upgrade policies and mid-cycle pro-rata billing credit calculations.
2. **Bob SLA Escalation**: Simulates a production outage breach, triggering thread history load, SLA manual vectors lookup, account checking, legal flagging, draft reply preparation, and supervisor routing (7 steps).
3. **Karen Churn Threat**: Scrapes live reputation metrics, retrieves refund playbooks, and flags VIP churn alert.
4. **GDPR Request**: Exercises data portability requests, filing legal notifications and compliance tasks.
5. **Security Ransomware Threat**: Blocks auto-replies immediately, quarantining threats and forwarding details to Security squads.
