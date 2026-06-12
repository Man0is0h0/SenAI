# SenAI Solutions - API Developer Integration Guide & Operational Policies

## 1. Executive Summary & Purpose
This document provides the technical integration guidelines, header requirements, rate limiting boundaries, and API deprecation policies for the SenAI CRM Intelligence Platform. Developing external integrations and maintaining sync pipelines requires compliance with these parameters. All engineers, integration partners, and autonomous routing agents must reference these rules when addressing client API errors.

---

## 2. API Versioning and Sunset Timeline

SenAI Solutions maintains two active versions of its public developer API: **API v1** and **API v2**.

### API v1 Deprecation Schedule
- **Sunset Date**: API v1 will be officially deprecated and shut down on **December 31, 2023**.
- **Migration Window**: All clients must migrate their existing webhooks and API clients to API v2 prior to the sunset date. Post December 31, any request targeting the `/v1/` endpoint will return an `HTTP 410 Gone` error.
- **Breaking Changes in v2**:
  1. **Authentication Header**: Changed from query-parameter auth token to bearer token formatting in headers.
  2. **Response Structure**: Search and list endpoints enforce mandatory JSON pagination.
  3. **Webhook Verification**: All inbound webhooks require cryptographic signature verification using the `X-SenAI-Signature` header.

---

## 3. Mandatory Request Headers

Every request to the SenAI API must include specific header properties. Failure to supply these returns immediate validation errors.

```
GET /api/v2/contacts HTTP/1.1
Host: api.senai.io
Authorization: Bearer senai_live_8f3a9e2d...
X-Workspace-ID: ws_991823902
Content-Type: application/json
```

### Required Header Attributes
1. **Authorization**: Must contain the bearer token credential formatted as `Bearer <your_api_key>`.
2. **X-Workspace-ID**: The unique identifier of the targeting business workspace. Requests omitting this header receive an `HTTP 400 Bad Request` containing an `MISSING_WORKSPACE_HEADER` error code.
3. **Content-Type**: Required to be `application/json` for all POST, PUT, and PATCH operations.

---

## 4. API Rate Limiting Policies

To protect platform availability and prevent usage spikes, SenAI Solutions enforces strict rate limits per workspace based on subscription tiers.

### Rate Limits by Subscription Tier

| Subscription Tier | Rate Limit Ceiling (Per Minute) | Burst Limit (Per Second) | HTTP Status Code on Breach | Retry-After Header Included |
| :--- | :--- | :--- | :--- | :--- |
| **Free / Basic** | 60 requests | 5 requests | `429 Too Many Requests` | Yes |
| **Standard** | 300 requests | 15 requests | `429 Too Many Requests` | Yes |
| **Pro** | 1,000 requests | 50 requests | `429 Too Many Requests` | Yes |
| **Enterprise** | 5,000 requests | 100 requests | `429 Too Many Requests` | Yes |

### Rate Limit Increase Policy
- Accounts on the **Enterprise Plan** can request temporary or permanent rate limit increases up to **10,000 requests per minute** to support bulk imports or migration sprints.
- Rate limit increases must be approved by the Infrastructure Architect and configured via the database control plane.

---

## 5. Webhook Signatures Verification

Inbound webhooks sent from SenAI to client servers are cryptographically signed to guarantee authenticity.

### Verification Algorithm
Clients should compute an HMAC hex digest using the `SHA256` hashing algorithm.
- **Key**: The unique Webhook Secret provided in the developer console.
- **Message**: The raw request body string concatenated with the timestamp header: `timestamp + '.' + raw_body`.
- **Comparison**: Compare the calculated hash with the value of the `X-SenAI-Signature` header.

---

## 6. Frequently Asked Questions (FAQ)

### Q1: What happens if I exceed my tier's rate limit?
Your API client will receive an `HTTP 429 Too Many Requests` status code. The response includes a `Retry-After` header indicating the number of seconds you must wait before submitting your next request.

### Q2: Is there a separate API key required for API v2?
No. Your existing API keys are compatible with both version endpoints. However, you must update the request format to supply the key in the headers as a Bearer token rather than a query parameter.

### Q3: How do I test my integration without triggering real webhooks?
We provide a mock developer environment endpoint (`api.sandbox.senai.io`) which replicates all live endpoints but redirects emails to a virtual sandbox inbox.

---

## 7. Edge Cases and Conflict Resolution

### Handling HTTP 403 Forbidden Errors
If an API client receives an `HTTP 403 Forbidden` response:
- Verify that the `X-Workspace-ID` matches the workspace credentials of the account.
- Check if your API key has been revoked due to late payments or security rotation policies.
- Ensure you are not attempting to access v2 endpoints (like POST `/v2/events`) using a key scope that has only been authorized for legacy `/v1/` endpoints.
