# Evaluator Demonstration Walkthrough

This document guides you step-by-step through the CRM operations platform to verify all technical requirements.

---

## Demo Preparation
1. Ensure the platform is running at `http://localhost:3000`.
2. Verify the top right badge displays **`🟢 Connected`** (proving active WebSocket status).
3. Confirm the **`Executive Demo`** toggle is enabled (this displays the scenario controls and live event streams).

---

## 1. Inbox Triage Room Overview
- **Action**: Load `http://localhost:3000`. Observe the dashboard sections.
- **Verification**: 
  - The left pane represents the **Triage Inbox** with search controls, category dropdown filters, and status tabs (Needs Human, Auto-Replied, etc.).
  - The middle pane shows the active **Thread conversation history**.
  - The right pane displays the **Agent Decision Card**, **Contact CRM status**, and **RAG Grounding** cards.
- **Demonstrates**: Multi-pane UI layout matching modern CRM dashboards.

---

## 2. Bob SLA Escalation Scenario (P0 Incident)
- **Action**: Click the **`▶ Bob SLA Escalation`** button on the top panel.
- **Observation**:
  - The bottom **Live Operations Feed** instantly rolls through events:
    1. `EmailIngested` (Bob's email is received)
    2. `ClassificationCompleted` (analyzed category as `Legal` and urgency as `Critical`)
    3. `AgentActionCreated` (ReAct loop logs starting)
    4. `EscalationTriggered` (raised safety escalations)
  - Bob's thread dynamically jumps to the top of the Triage list and is automatically selected.
- **Action**: Review the middle and right panels.
- **Verification**:
  - **Highlighted Entities**: The email text highlights money values and order indicators.
  - **Agent Decision Summary**: Displays `Category: Legal`, `Urgency: Critical`, and `Human Review: Required`.
  - **Agent Reasoning Trace**: Click to expand. Observe the 6 ReAct steps: history read -> SLA Credit Policy vectors search -> account status checks -> legal hold flagging -> empathetic response drafting -> supervisor routing.
  - **RAG Grounding**: Shows `sla_policy.md` matched at high similarity (e.g., 0.94) containing specific uptime and credit calculation paragraphs.
- **Demonstrates**: Vector search RAG grounding, multi-step ReAct agent tool chains, and human-in-the-loop triggers.

---

## 3. Karen Churn Threat Scenario (Reputation Alert)
- **Action**: Click the **`▶ Karen Churn Threat`** button.
- **Observation**:
  - Live WebSocket timeline registers events. Karen's thread appears in the inbox.
- **Action**: Click on Karen's thread and review details.
- **Verification**:
  - **Contact Card**: Shows Karen's company name, account value, and a **red Churn Risk progress bar (70%)** indicating an elevated danger profile.
  - **Decision Summary**: Urgency is classified as High. HITL flag evaluates to `Required` (triggered since VIP status is true and churn risk >= 0.40).
  - **Agent Reasoning Trace**: Shows live sentiment scraping tools called over Trustpilot metrics (returning Karen's poor client reviews).
  - **RAG Grounding**: Matched `refund_policy.md` vectors containing playbooks and coupon credits.
- **Demonstrates**: Web reputation scraping tools, contact profile caching, and custom VIP safety triggers.

---

## 4. GDPR Data Request Scenario (Compliance Hold)
- **Action**: Click the **`▶ GDPR Request`** button.
- **Observation**:
  - Marcus Del's thread is ingested and selected.
- **Action**: Review the right-hand panel.
- **Verification**:
  - **Agent Decision Summary**: Category is classified as `Compliance`, and Final Action is `Escalate`.
  - **Agent Reasoning Trace**: ReAct logs show the agent calling `flag_for_legal` and creating compliance tasks.
  - **Proposed Response Draft**: Textbox contains a formal acknowledgement draft explicitly citing the statutory **30-day delivery window** and GDPR Article 20 requirements, which the supervisor can edit.
- **Demonstrates**: Compliance rule heuristics, automated task ticket logging, and editable draft replies.

---

## 5. Ransomware Threat Scenario (Security Block)
- **Action**: Click the **`▶ Security Ransomware Threat`** button.
- **Observation**:
  - Live event stream logs a critical security threat notification.
- **Action**: Review the Triage Workspace.
- **Verification**:
  - **Triage Card**: Displays a Critical red badge for Urgency and a red Security category badge.
  - **Contact Panel**: The proposed response textarea is empty. The **Approve & Send** button is disabled/hidden to prevent any automated replies to attackers.
  - **Supervisor Options**: Only the **Escalate Review** and **Mark as Spam** buttons are enabled to lock quarantine.
- **Demonstrates**: Security heuristics pre-filters, automatic quarantine containment, and automated auto-reply suppression.

---

## 6. Executive Analytics Dashboard
- **Action**: Click the **`Reputation Analytics`** link in the top navigation bar.
- **Verification**:
  - The dashboard displays 5 quick metrics card grids (processed counts, escalations, auto-resolutions, human reviews, security events).
  - **Sentiment Chart**: Area/line graph showing historical customer sentiment scores.
  - **Category Volume**: Pie chart showing category counts.
  - **Churn Risk Accounts**: Bar chart listing top accounts in danger.
  - **Security Logs**: List tracking ransomware extortions.
- **Demonstrates**: Recharts visual reporting and historical analysis queries.
