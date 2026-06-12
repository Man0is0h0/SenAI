# SenAI Solutions - Regulatory Compliance & Data Security FAQ

## 1. Executive Summary & Purpose
This document provides the compliance frameworks, data portability standards, HIPAA BAA availability guidelines, and GDPR processing protocols for the SenAI CRM Intelligence Platform. Protecting user data privacy and maintaining compliance with regulatory acts (GDPR, HIPAA, SOC 2) is a core requirement of our enterprise software. All compliance officers, engineers, and autonomous agents must utilize this document when triaging data request inquiries.

---

## 2. HIPAA Compliance & Business Associate Agreements (BAA)

SenAI Solutions supports the storage and processing of Protected Health Information (PHI) under specific configurations.

### HIPAA Operational Rules
1. **BAA Requirement**: Customers must execute a formal **Business Associate Agreement (BAA)** with SenAI Solutions prior to uploading or processing any Protected Health Information (PHI). Processing PHI without an active BAA is a breach of our Terms of Service.
2. **Availability**: BAAs are available exclusively to clients subscribed to the **Enterprise Tier** with a minimum of 200 seats.
3. **Encryption Standard**: Under the HIPAA profile, all data must be encrypted using AES-256 at rest and TLS 1.3 in transit.
4. **Dedicated Hosting**: HIPAA instances must utilize dedicated database containers with isolated encryption keys to prevent multi-tenant cross-talk.

---

## 3. GDPR Data Portability & Deletion Protocols

SenAI Solutions complies fully with the General Data Protection Regulation (GDPR). 

### Processing Article 20 Portability Requests
Under **GDPR Article 20**, individuals have the right to receive their personal data in a structured, commonly used, and machine-readable format.

```
POST /api/v2/compliance/export
Authorization: Bearer senai_admin_key...
{
  "email": "marcus.del@fintech-startup.co",
  "request_type": "GDPR_ARTICLE_20_PORTABILITY"
}
```

### Portability Workflow Rules
- **Statutory Timeline**: The export payload must be compiled and delivered to the requesting user within exactly **30 calendar days** of the request registration.
- **Routing**: Upon receipt, the ticket must be flagged immediately for legal review (`flag_for_legal()`) and assigned to the Data Protection Officer (DPO). The automated triage agent must never send auto-replies containing user personal data without human sign-off.
- **Format**: The export bundle is generated as a password-protected zip file containing JSON files mapping contacts, threads, and communications history.

---

## 4. SOC 2 Type II Certification Status

### Security Audits
SenAI Solutions undergoes annual independent audits to maintain its **SOC 2 Type II** certification.
- **Scope**: The audit covers the Trust Services Criteria of Security, Confidentiality, and Availability.
- **Report Sharing**: Our latest SOC 2 Type II audit report is available for review by active Enterprise clients and prospects under a signed Non-Disclosure Agreement (NDA). The report cannot be shared publicly or distributed without approval.
- **Continuous Monitoring**: Internal security controls (e.g. system configurations, IAM access patterns, vulnerability scans) are monitored continuously using automated security compliance tools.

---

## 5. Global Data Residency Options

To comply with local data sovereign laws, SenAI Solutions offers flexible hosting regions.

| Hosting Region | Server Infrastructure | Regulatory Compliance | Default Target Audience |
| :--- | :--- | :--- | :--- |
| **US-East** | AWS Northern Virginia | HIPAA, SOC 2 Type II, CCPA | US domestic accounts |
| **EU-West** | AWS Frankfurt | GDPR, German BDSG, SOC 2 | European Union accounts |
| **APAC-South** | AWS Singapore | APRA, local privacy acts | Asian-Pacific accounts |

### Data Localization Rule
Once a workspace is initialized in a specific hosting region, all database rows, vector indexes, and backups remain strictly localized within that region. Cross-border transfers are disabled by default.

---

## 6. Frequently Asked Questions (FAQ)

### Q1: Can we sign a BAA on a Standard or Pro subscription plan?
No. Business Associate Agreements require dedicated hardware configurations and audit logs which are only available on the Enterprise subscription tier.

### Q2: What happens when a user submits a GDPR Article 17 "Right to Erasure" request?
The request must be approved by the DPO. Once approved, all databases, vector chunks, and cache entries associated with the user's email are permanently deleted from all active servers. Backups are cleared within 30 days.

### Q3: How do I request a copy of the latest SOC 2 Type II report?
Submit a request through your account manager or email `compliance@senai.io`. A compliance officer will issue an NDA link to securely deliver the report.

---

## 7. Edge Cases and Conflict Resolution

### Conflicting Regulatory Requirements
In cases where local compliance mandates conflict (e.g., a GDPR deletion request vs. financial tax audit record retention):
- The DPO will evaluate the legal priority.
- Relational billing data (invoices, transaction logs) will be kept for financial compliance, but personal details (email history, CRM notes) will be redacted and anonymized.
- The action must be logged in the audit trail.
