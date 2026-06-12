# API Documentation & Schema References

This document details request/response contracts, example payloads, and error codes for the CRM Intelligence Platform backend.

---

## Base Configuration
- **HTTP API Base URL**: `http://localhost:8000/api` (or `/` depending on route prefixes)
- **WebSockets Base URL**: `ws://localhost:8000/ws`

---

## 1. Ingestion Pipeline

### POST `/api/ingest`
Ingests a new raw email payload, links it to threads/contacts, and enqueues background triage processing.

#### Request Schema (JSON)
```json
{
  "message_id": "string",
  "thread_id": "string",
  "sender": "string (email)",
  "subject": "string",
  "body": "string",
  "timestamp": "string (ISO-8601)"
}
```

#### Example Payload
```json
{
  "message_id": "msg_060",
  "thread_id": "thread_bob_outage",
  "sender": "bob.jones@enterprise.net",
  "subject": "Escalation: SLA Breach",
  "body": "Our production servers suffered an incident. We require credit allocations per contract.",
  "timestamp": "2023-10-19T14:00:00Z"
}
```

#### Response (HTTP 202 Accepted)
```json
{
  "status": "success",
  "message": "Email ingested successfully, processing initiated",
  "email_id": 4,
  "job_id": "8b99040a-624d-4b44-aa28-fe0055dea314"
}
```

---

## 2. Inboxes & Threads

### GET `/api/threads`
Lists all active conversation threads with search queries, page indexes, and categorizations filters.

#### Query Parameters
- `search`: Substring matches sender name, subject, or email body.
- `category`: Filter by `Legal`, `Security`, `Billing`, `Compliance`, `Inquiry`, `Spam`.
- `urgency`: Filter by `Critical`, `High`, `Medium`, `Low`.
- `sentiment`: Filter by `Positive`, `Negative`, `Neutral`.
- `status`: Filter by `Open`, `Resolved`, `Escalated`, `Ignored`, `Needs Human`, `Auto-Replied`, `Spam`.
- `page`: Page index (default: `1`).
- `limit`: Items per page (default: `20`).

#### Response (HTTP 200 OK)
```json
{
  "status": "success",
  "total": 1,
  "page": 1,
  "limit": 20,
  "threads": [
    {
      "id": 1,
      "thread_id": "thread_bob_outage",
      "subject": "Escalation: SLA Breach",
      "sender_email": "bob.jones@enterprise.net",
      "first_seen_at": "2023-10-19T14:00:00Z",
      "last_updated_at": "2023-10-19T14:00:00Z",
      "status": "Open",
      "assigned_to": null,
      "contact": {
        "id": 1,
        "email": "bob.jones@enterprise.net",
        "name": "Bob Jones",
        "company": "Enterprise Net",
        "status": "Active",
        "churn_risk_score": 0.0
      },
      "emails_count": 1,
      "last_email": {
        "id": 4,
        "body": "Our production servers suffered...",
        "sentiment_score": -0.6,
        "category": "Legal",
        "urgency": "Critical",
        "requires_human": true,
        "status": "Processing",
        "timestamp": "2023-10-19T14:00:00Z"
      }
    }
  ]
}
```

### GET `/api/threads/{contact_email}`
Retrieves full chronological email logs and matching dynamic vector RAG groundings for a client.

#### Response (HTTP 200 OK)
```json
{
  "status": "success",
  "contact_email": "bob.jones@enterprise.net",
  "threads": [
    {
      "thread": {
        "id": 1,
        "thread_id": "thread_bob_outage",
        "subject": "Escalation: SLA Breach",
        "status": "Open",
        "assigned_to": null
      },
      "emails": [
        {
          "id": 4,
          "message_id": "msg_060",
          "sender": "bob.jones@enterprise.net",
          "body": "Our production servers suffered an incident...",
          "sentiment_score": -0.6,
          "category": "Legal",
          "urgency": "Critical",
          "requires_human": true,
          "confidence": 0.95,
          "status": "Processing",
          "timestamp": "2023-10-19T14:00:00Z",
          "reasoning_trace": [
            {
              "step": 1,
              "thought": "Bob Jones is raising a formal SLA breach...",
              "action": "get_thread_history",
              "observation": "Retrieved 1 emails."
            }
          ],
          "proposed_reply": "Hello Bob, we apologize for the downtime...",
          "final_action": "Escalate"
        }
      ],
      "rag_context": [
        {
          "source": "sla_policy.md",
          "section": "credit calculations",
          "chunk_text": "Downtime credit claims must be calculated by...",
          "similarity_score": 0.94
        }
      ]
    }
  ]
}
```

---

## 3. Agent & Replay Controllers

### POST `/api/agent/run/{email_id}`
Executes the multi-step LangGraph ReAct agent loop on the selected email and logs traces in the database.

#### Response (HTTP 200 OK)
```json
{
  "status": "success",
  "email_id": 4,
  "final_action": "Escalate",
  "requires_human": true,
  "draft_reply": "Hello Bob, we apologize for the outage...",
  "escalation_reason": "SLA Outage & Legal Claim Review Required",
  "reasoning_trace": [
    {
      "step": 1,
      "thought": "Bob is raising an SLA breach. Load history...",
      "action": "get_thread_history",
      "observation": "Retrieved 1 emails."
    }
  ]
}
```

### POST `/api/demo/replay/{scenario_name}`
Demo workflow replayer. Deletes old runs and injects matching seed threads.
- `scenario_name` options: `alice`, `bob`, `karen`, `gdpr`, `security`.

#### Response (HTTP 200 OK)
```json
{
  "status": "success",
  "scenario": "bob",
  "emails_ingested": 3,
  "trigger_email_id": 4
}
```

---

## 4. WebSockets Event Ticker

### WS `/ws/events`
Exposes real-time pushes of operational event logs.

#### Emitted Event Structures (JSON)
```json
{
  "event_type": "ClassificationCompleted",
  "timestamp": "2023-10-19T14:00:05.123456",
  "data": {
    "email_id": 4,
    "thread_id": "thread_bob_outage",
    "sender": "bob.jones@enterprise.net",
    "category": "Legal",
    "urgency": "Critical",
    "sentiment_score": -0.6,
    "confidence": 0.95,
    "requires_human": true
  }
}
```

---

## 5. Error Envelopes

The platform returns consistent error payloads matching this envelope:

```json
{
  "detail": "Descriptive error reason string detailing why the request failed."
}
```

### HTTP Error Codes
- **400 Bad Request**: Invalid parameters or unknown replay scenario name.
- **404 Not Found**: Thread or email record not found.
- **500 Internal Server Error**: Database failures or network API timeout.
