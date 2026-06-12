# SenAI Solutions - Operational Escalation Matrix & Routing Policies

## 1. Executive Summary & Purpose
This document establishes the official triage logic, severity triggers, communication pathways, and team escalation mappings for the SenAI CRM Intelligence Platform. When handling security breaches, legal notices, VIP account churn threats, and regulatory compliance actions, the system must route tasks instantly. All automated routing systems and support engineers must follow these escalation guidelines.

---

## 2. Escalation Channels and Accountable Teams

SenAI Solutions maintains five specialized escalation squads. Tickets must be assigned strictly based on domain definitions.

| Escalation Channel | Primary Owner | Target SLAs (Response) | Notification Protocol | Trigger Categories |
| :--- | :--- | :--- | :--- | :--- |
| **Legal / Compliance** | General Counsel | **1 hour** | Slack Alert + Email dispatch | Trademarks, GDPR requests, SLA breach notices, liability disputes |
| **Security Response** | CISO / SecOps | **15 minutes** | PagerDuty call + SMS alert | Ransomware threats, server breaches, suspicious admin logins |
| **Executive / PR** | VP Communications | **2 hours** | Email alert + Exec Slack Channel | PR crises, viral social media threats, major press inquiries |
| **VIP Account Management** | Dedicated CSM | **30 minutes** | Direct Slack ping | High value churn risks, VIP refund disputes (ARR > $10,000) |
| **DevOps / Technical** | SRE Lead | **15 minutes** | PagerDuty alert | System downtime, database leaks, silent bulk-import corruption |

---

## 3. Detailed Severity Triggers and Mappings

Triage depends on the specific event characteristics.

### 1. Legal Notice Triage
- **Keywords**: "Cease and Desist", "Trademark Infringement", "Under GDPR Article", "Legal Action", "SLA breach credit claim".
- **Action**: Suppress all automatic email replies (`send_auto_reply() = False`). Trigger legal routing (`flag_for_legal()`). Assign ticket to the General Counsel queue.

### 2. Security Threat Triage
- **Keywords**: "Send BTC", "exfiltrated customer records", "dark web", "suspicious login North Korea".
- **Action**: Classify as Critical. Instantly page the SRE/Security response team on PagerDuty. Do **not** send auto-replies to the attacker (which validates active inbox presence). Lock credentials if necessary.

### 3. VIP Churn Triage
- **Keywords**: "extremely unhappy", "cancelling subscription", "Trustpilot G2 reviews", "STILL NO REPLY".
- **Action**: Check account value. If ARR > $10,000, trigger VIP escalation alert. Draft a retention credit offer using the CS playbook. Assign to the dedicated Customer Success Manager.

### 4. Technical / SRE Outage Triage
- **Keywords**: "403 on /v2/events", "Memory Leak Worker 94%", "silently failing CSV import".
- **Action**: Trigger SRE PagerDuty. Track downtime minutes to compile SLA reports. Deliver Root Cause Analysis within 24 hours.

---

## 4. Operational Routing Flowchart

```
             Inbound Email Ingested
                       |
                       v
             Heuristic Pre-filter
            /          |           \
           /           |            \
   Spam/Ignore     Security/P0     Standard Process
       |               |                 |
       v               v                 v
    Discard       SecOps/SRE        RAG & LLM
                  PagerDuty      Classification
                                         |
                                         v
                                Agent Orchestrator
                               /         |        \
                              /          |         \
                         Auto-Reply   HITL Gate   Legal/VIP Churn
                             |           |              |
                             v           v              v
                          Dispatch   Human Review  Escalation Matrix
                                     & Approval      Target Squad
```

---

## 5. Frequently Asked Questions (FAQ)

### Q1: What happens if a ticket fits multiple escalation categories?
If an incident fits multiple categories (e.g. a ransomware threat which is both a Security Incident and an Executive PR crisis), the **highest-priority SLA** takes precedence. In this case, Security Response (15 mins SLA) takes ownership and loops in PR.

### Q2: Can a customer request direct escalation to the General Counsel?
Yes. If the customer indicates they are filing formal legal disputes, the system raises a legal flag and routes the communication history to the legal queue.

### Q3: What is the notification protocol for SRE alerts during off-hours?
Critical P0/P1 alerts trigger SMS and automated PagerDuty voice calls to the SRE engineer on-call. Low/Medium issues are queued for standard business hours.

---

## 6. Edge Cases and Conflict Resolution

### Dealing with Extortion & Ransomware
- Never negotiate or reply to blackmail or extortion emails.
- Route details to General Counsel and SecOps.
- Preserve server logs and database trace records for federal law enforcement review.
- Do not announce the incident publicly until the impact scope is verified by security leads.
