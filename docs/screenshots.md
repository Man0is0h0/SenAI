# Visual Screenshot Plan for Evaluation

This plan describes the 8 key screenshots required for the project submission, explaining where to capture them and what specific components must be visible.

---

## 1. `01-dashboard.png` (Triage Inbox Room)
- **Capture Location**: Root URL `http://localhost:3000` with multiple threads loaded.
- **Visible Elements**: The Left inbox thread card list, category filters, top scenario panel, and bottom event feed.
- **Purpose**: Demonstrates the overall multi-pane glassmorphic operations center layout.

---

## 2. `02-thread-workspace.png` (Thread Viewer & Highlights)
- **Capture Location**: Center pane while Bob SLA outage thread is selected.
- **Visible Elements**: Chat history list, user/support circular avatar cards, and **high-contrast underlines** highlighting monetary values and incident markers.
- **Purpose**: Showcases context-aware thread understanding and custom entity regex styling.

---

## 3. `03-agent-trace.png` (ReAct Loop Timeline)
- **Capture Location**: Center pane, expanded **Agent Reasoning Trace** timeline.
- **Visible Elements**: Step-by-step numbers (1 to 6) representing ReAct nodes, including distinct color-coded headers for **Thoughts**, **Actions** (terminal code snippets), and **Observations**.
- **Purpose**: Proves autonomous multi-step reasoning transparency and safety cutoff limits.

---

## 4. `04-rag-evidence.png` (RAG Vector Transparency)
- **Capture Location**: Right bottom panel while Bob or Karen is selected.
- **Visible Elements**: Retrieved knowledge manuals list (`sla_policy.md` or `refund_policy.md`), similarity cosine match scores (e.g. `0.94`), and matching text chunks.
- **Purpose**: Highlights model grounding to mitigate hallucinations and ensure SLA/legal correctness.

---

## 5. `05-scenario-replay.png` (Scenario Control Hub)
- **Capture Location**: Top widget section of the home page.
- **Visible Elements**: The row of scenario buttons (Alice, Bob, Karen, GDPR, Security) with active loading spinner state during injection.
- **Purpose**: Highlights evaluator-friendly design and click-to-run automation testing.

---

## 6. `06-analytics.png` (Executive Metrics Dashboard)
- **Capture Location**: `/analytics` page.
- **Visible Elements**: Sentiment slope area lines, category breakdown pie charts, churn risk bar graphs, and the quick summary statistics cards grid.
- **Purpose**: Validates Recharts integration and historical business analytics reporting.

---

## 7. `07-security-escalation.png` (Ransomware Containment Quarantine)
- **Capture Location**: home page with Hacker ransomware thread selected.
- **Visible Elements**: Red critical badges in lists, empty/withheld reply drafts, disabled **Approve & Send** button, and active **Escalate Review** triggers.
- **Purpose**: Demonstrates security quarantining, and compliance blocks to block outgoing replies to extortionists.

---

## 8. `08-gdpr-workflow.png` (Compliance Article 20 Audit)
- **Capture Location**: home page with GDPR Data Export thread selected.
- **Visible Elements**: Legal category flags, JIRA compliance task ID, and the generated response draft explicitly referencing the statutory **30-day window**.
- **Purpose**: Validates GDPR compliance controls and supervisor draft review capability.
