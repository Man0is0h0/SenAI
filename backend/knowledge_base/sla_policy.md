# SenAI Solutions - Service Level Agreement (SLA) Policy

## 1. Executive Summary & Purpose
This Service Level Agreement (SLA) defines the performance standards, uptime commitments, priority triage definitions, and compensation credit frameworks for SenAI Solutions. Ensuring high system availability and rapid response times is a core tenet of our enterprise operations. All engineering staff, customer support leads, and autonomous agents must calculate service credits and process incident resolution timelines according to the rules in this document.

---

## 2. System Uptime Guarantee

SenAI Solutions guarantees a **Monthly Uptime Percentage of 99.9%** (three nines) for all paying clients (Standard, Pro, and Enterprise).

### Uptime Measurement Definition
System Uptime is calculated per calendar month based on the following formula:

$$\text{Monthly Uptime \%} = \frac{\text{Total Minutes in Month} - \text{Minutes of Unscheduled Outage}}{\text{Total Minutes in Month}} \times 100$$

### Exclusions from Uptime Calculations
- **Scheduled Maintenance**: Outages scheduled at least 48 hours in advance, lasting no more than 60 minutes, and executed between 02:00 and 04:00 EST on weekends.
- **Client Side Issues**: Failures caused by client integration issues, custom network configurations, or ISP disruptions.
- **Force Majeure**: Unforeseen external events (e.g. natural disasters, major hosting provider regional failure).

---

## 3. Incident Severity Levels & Response Times

Incidents are classified into four severity tiers. Triage must occur immediately on ingestion.

| Severity Tier | Priority | Core Definition | Initial Response Target | Status Updates Interval | Target Resolution Time |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **P0 (Critical)** | Urgent | Complete system outage, database unreachable, or core API failing for all users. | **15 minutes** | Every 30 minutes | Under 2 hours |
| **P1 (High)** | High | Critical feature broken (e.g. RAG queries failing, ingestion queue stalled). No workaround. | **1 hour** | Every 2 hours | Under 8 hours |
| **P2 (Medium)** | Medium | Minor feature malfunction or performance degradation. Workaround exists. | **4 hours** | Every 24 hours | Under 48 hours |
| **P3 (Low)** | Low | General questions, UI cosmetics, documentation clarifications. | **12 hours** | Upon resolution | Under 5 days |

### Incident Lifecycle & Root Cause Analysis (RCA)
- **RCA Delivery SLA**: For all **P0 (Critical)** outages, SenAI Solutions is contractually obligated to deliver a comprehensive **Root Cause Analysis (RCA)** report to affected Enterprise and Pro clients within exactly **24 hours** of the resolution of the incident.
- The RCA must outline: the timeline of events, the underlying cause of failure, immediate correction steps taken, and long-term preventative actions.

---

## 4. Service Credit Calculation Formula

If SenAI Solutions fails to meet the 99.9% uptime guarantee during a billing cycle, eligible clients are entitled to receive **Service Credits** applied to their next invoice.

### Service Credit Rates
Credits are calculated based on the total duration of unscheduled downtime in the calendar month:

| Monthly Uptime Percentage | Unscheduled Downtime Duration | Service Credit Percentage |
| :--- | :--- | :--- |
| **>= 99.90%** | Under 43 minutes | **0% (Compliant)** |
| **99.00% to 99.89%** | 43 minutes to 7.2 hours | **10% of monthly fee** |
| **95.00% to 98.99%** | 7.2 hours to 36 hours | **25% of monthly fee** |
| **< 95.00%** | Over 36 hours | **50% of monthly fee** |

### Alternative Credit Calculation for Outages
For specific high-stakes accounts, the following credit calculation rule applies:
- Clients receive a **10% billing credit for every 30 minutes of continuous downtime** experienced during a P0 incident.
- The maximum total credit issued per billing cycle is capped at **100% of the client's monthly subscription fee**.

### Service Credit Calculation Example
An Enterprise client paying $5,000/month experiences a continuous system outage of **47 minutes**:
- **Continuous Downtime**: 47 minutes (counts as one 30-minute block since it does not reach the second 30-minute block, or rounded per contract terms).
- Under the 10% per 30m rule: $(47 \text{ mins} / 30 \text{ mins}) \rightarrow 1 \text{ block (rounded down)} \times 10\% = 10\% \text{ credit}$.
- **Credit Value**: $5,000.00 * 0.10 = **$500.00**
- **Billing Outcome**: The client receives a credit of **$500.00** applied to their next monthly invoice.

---

## 5. Claiming Service Credits

### Credit Claim Protocol
1. **Notice Requirement**: Clients must submit a formal credit claim request via their account manager or support ticket within **14 business days** of the outage event.
2. **Evidence**: The request must include the client's specific workspace identifier, transaction records, and timestamp logs verifying the outage period.
3. **Approval**: Credits are validated by our DevOps team against internal monitoring logs and authorized by the Finance Director.

---

## 6. Frequently Asked Questions (FAQ)

### Q1: Does a temporary slowdown of the dashboard count as downtime?
No. General slowdowns do not constitute an outage under the SLA. Outages require verified server unreachability or API request failure rates exceeding 5% globally.

### Q2: What happens if an outage is caused by our cloud hosting provider (e.g. AWS)?
Outages originating from our upstream hosting provider are included in our uptime calculations. SenAI assumes responsibility for vendor outages and issues SLA credits accordingly.

### Q3: When are service credits paid out?
Service credits are never paid out as cash refunds. They are applied strictly as billing adjustments on the next invoice.

---

## 7. Edge Cases and Conflict Resolution

### Multiple Outages in One Month
If an account suffers multiple separate outages within a single calendar month, the downtime minutes are summed to compute the final Monthly Uptime Percentage.

### Exceeding Target Resolution Times
Target resolution times (e.g. 2 hours for P0) are operational goals and do not trigger financial service credits. Financial credits are tied exclusively to the cumulative monthly uptime metrics.
