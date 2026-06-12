# Technical Demonstration Video Script

- **Length**: 5–7 Minutes
- **Speaker Role**: Senior Solutions Architect / Technical Lead
- **Target Audience**: Evaluators and Technical Review Committee

---

## 1. Opening & Project Overview (0:00 - 1:00)

### Visual View
- Full-screen view of the browser showing the Next.js Operations Dashboard (`http://localhost:3000`).
- Cursor hover over the top header and connection status badge.

### Narration Script
> "Hello everyone, and welcome to this technical walkthrough of the SenAI CRM Operations Center.
> 
> In this demo, we will explore a production-ready AI-powered platform designed to autonomously ingest, triage, analyze, ground, and resolve customer communications in real time.
> 
> Looking at the dashboard, you will notice our live connection status badge in the top right. It currently displays 'Connected' because we have established a real-time WebSocket channel to our backend event bus.
> 
> Let's look at how the system handles complex, high-stakes customer scenarios."

---

## 2. Solution Architecture Summary (1:00 - 1:45)

### Visual View
- Toggle over to the root `README.md` file in the IDE or show the architecture flowchart image.

### Narration Script
> "Before we run our live demo replays, let's summarize the backend pipeline architecture.
> 
> The application uses a multi-layer intelligence engine built with FastAPI and PostgreSQL. 
> 
> When an email arrives, it undergoes synchronous security heuristics pre-filtering, local RAG vector retrieval, and LLM-based category and entity classification.
> 
> Following classification, the context is handed off to a compiled LangGraph ReAct agent that loops step-by-step to execute business tools.
> 
> Finally, a Human-in-the-Loop safety gate checks compliance and risk rules before dispatching any auto-replies.
> 
> Let's see this in action."

---

## 3. Scenario 1: Bob Jones SLA Outage Escalation (1:45 - 3:00)

### Visual View
- Switch back to the browser dashboard. Click the **`▶ Bob SLA Escalation`** scenario button.
- Point to the bottom **Live Operations Feed** timeline logs scrolling up.
- Click on Bob's thread in the list, then expand the **Agent Reasoning Trace** in the center pane.

### Narration Script
> "I will trigger our first test case: Bob's SLA escalation. By clicking this button, our scenario replay engine resets database states and injects Bob's email thread.
> 
> Notice the live event feed at the bottom instantly logs: 'EmailIngested', 'ClassificationCompleted', and the ReAct timeline logs.
> 
> Let's click on Bob's thread. The email body highlights monetary amounts and ticket ID entities.
> 
> Our Agent Decision Card shows the thread has been triaged as a Legal category with Critical urgency.
> 
> Expanding the Reasoning Trace, we can see the agent's step-by-step thinking loop: it read the conversation history, searched the vector manual database for SLA credits formulas, verified Bob's subscription status, flagged the thread for legal holds, drafted an empathetic response, and routed the ticket to supervisors.
> 
> Looking at the RAG Grounding card, we can inspect the exact paragraphs from `sla_policy.md` matched at 94% similarity that informed this decision."

---

## 4. Scenario 2: Karen Refund & Reputation Scrape (3:00 - 4:15)

### Visual View
- Click the **`▶ Karen Churn Threat`** scenario button.
- Select Karen's card in the inbox, and point to the **Churn Risk Score progress bar** in the right contact panel.

### Narration Script
> "Now let's trigger the Karen Churn Threat scenario.
> 
> Select Karen's card. Here we see our web scraper tools in action. The agent autonomously identified a public review threat, scraped Trustpilot's ratings for the company, and cached the results.
> 
> Looking at the Contact Profile, the progress bar indicates an elevated **70% Churn Risk**. 
> 
> Because Karen is marked as a VIP status customer and has a high risk score, the HITL gate evaluated to 'Required', locking our auto-reply and routing the draft to supervisors for manual verification. 
> 
> We can review the proposed discount coupon draft reply in the text area."

---

## 5. Scenario 3: Ransomware Extortion Containment (4:15 - 5:00)

### Visual View
- Click the **`▶ Security Ransomware Threat`** scenario button.
- Select the Ransomware thread card, hover over the disabled **Approve & Send** button.

### Narration Script
> "Next, I'll run the Ransomware Threat scenario. 
> 
> Notice how the system immediately flags the category as Security and the urgency as Critical.
> 
> Because this is a high-risk security extortion threat, our heuristics and classifiers immediately blocked any automated draft reply generation.
> 
> You'll notice the 'Approve & Send' button is completely hidden, and only supervisor escalate/spam commands are active, ensuring absolute quarantine of the security threat."

---

## 6. Analytics Overview & Closing (5:00 - 6:00)

### Visual View
- Click the **`Reputation Analytics`** tab in the navbar. Scroll down to show Recharts lines, pies, and bar charts.

### Narration Script
> "Finally, let's review the Reputation Analytics page.
> 
> Here we see aggregate operations metrics: total emails triaged, escalations, and auto-resolutions.
> 
> Our Recharts widgets display customer sentiment slopes, category counts, top at-risk clients, and security incident trackers.
> 
> In conclusion, the platform provides a robust, real-time AI Operations Center. It combines fast pre-filter heuristics, vector RAG grounding, LangGraph ReAct logs, and safety gates suitable for technical enterprise environments.
> 
> Thank you for your time."
