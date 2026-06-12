import os
import json
import logging
import re
import time
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

logger = logging.getLogger("classifier")

# Attempt initializing Gemini SDK
try:
    import google.generativeai as genai
    if GEMINI_API_KEY:
        genai.configure(api_key=GEMINI_API_KEY)
        # Use standard model tier
        gemini_model = genai.GenerativeModel("gemini-2.5-flash")
        logger.info("Initialized Gemini LLM Classifier successfully.")
        USE_REAL_LLM = True
    else:
        logger.warning("GEMINI_API_KEY environment variable not set. Falling back to rule-based mock LLM classifier.")
        USE_REAL_LLM = False
except Exception as e:
    logger.warning(f"Could not load google-generativeai libraries ({e}). Falling back to rule-based mock LLM classifier.")
    USE_REAL_LLM = False


CLASSIFICATION_PROMPT_TEMPLATE = """You are the AI core of an Agentic CRM system. 
Analyze the following email, thread history, and RAG context, and output a structured JSON response.

<EMAIL_CONTENT>
Sender: {sender}
Subject: {subject}
Body: {body}
</EMAIL_CONTENT>

<THREAD_HISTORY>
{thread_history}
</THREAD_HISTORY>

<RAG_CONTEXT>
{rag_context}
</RAG_CONTEXT>

You MUST analyze:
1. Category: Must be exactly one of: "Complaint", "Inquiry", "Bug Report", "Feature Request", "Compliance", "Legal", "Billing", "Spam", "Internal", "Security", "Other"
2. Sentiment: Must be exactly one of: "Positive", "Neutral", "Negative", "Mixed"
3. Urgency: Must be exactly one of: "Critical", "High", "Medium", "Low"
4. Requires Human: Set to true if the category is "Legal", "Compliance", "Critical Security", or if confidence is low.
5. Entity Extraction: Extract lists for: "order_ids", "ticket_ids", "monetary_amounts", "deadlines", "products_mentioned"
6. Suggested Reply: Draft an empathetic and helpful reply grounded strictly in the RAG policy context. Cite the specific policy files (e.g. [refund_policy.md]) used.
7. Confidence Score: A float from 0.0 to 1.0. Assess your confidence level dynamically based on context clarity and intent. For clear requests with unambiguous categories, use high confidence (e.g., 0.90 - 1.0). For ambiguous queries, mixed intents, or insufficient context, use lower confidence (e.g., < 0.70). Do not default to a static value.

Your response must be a valid JSON object ONLY, conforming to this schema:
{{
  "category": "Complaint|Inquiry|Bug Report|Feature Request|Compliance|Legal|Billing|Spam|Internal|Security|Other",
  "sentiment": "Positive|Neutral|Negative|Mixed",
  "sentiment_score": -1.0 to 1.0,
  "urgency": "Critical|High|Medium|Low",
  "requires_human": true|false,
  "confidence": 0.0 to 1.0,
  "reason": "Explain your decisions in 2 sentences.",
  "suggested_reply": "Draft reply here...",
  "detected_entities": {{
    "order_ids": [],
    "ticket_ids": [],
    "monetary_amounts": [],
    "deadlines": [],
    "products_mentioned": []
  }}
}}
Return JSON only. Do not enclose in markdown block code wrappers.
"""

def classify_email_with_llm(
    sender: str,
    subject: str,
    body: str,
    thread_history: List[Dict[str, Any]],
    rag_context: List[Dict[str, Any]],
    retries: int = 3
) -> Dict[str, Any]:
    """
    Classifies an email by combining content, history, and retrieved RAG context.
    Calls Gemini API with automatic JSON validation and retries, falling back to
    deterministic mock classification if credentials are not configured.
    """
    if not USE_REAL_LLM:
        return _mock_llm_classify(sender, subject, body, thread_history, rag_context)

    # Format Prompt Inputs
    history_str = ""
    for index, msg in enumerate(thread_history):
        history_str += f"[{index+1}] {msg.get('sender')}: {msg.get('subject')} - {msg.get('body')[:200]}...\n"
        
    rag_str = ""
    for index, chunk in enumerate(rag_context):
        rag_str += f"[{index+1}] Document: {chunk.get('source')} (Section: {chunk.get('section')}) - Content: {chunk.get('content')}\n"

    prompt = CLASSIFICATION_PROMPT_TEMPLATE.format(
        sender=sender,
        subject=subject,
        body=body,
        thread_history=history_str if history_str else "No prior history.",
        rag_context=rag_str if rag_str else "No context loaded."
    )

    for attempt in range(retries):
        try:
            response = gemini_model.generate_content(
                prompt,
                generation_config={"response_mime_type": "application/json"}
            )
            raw_text = response.text.strip()
            
            # Clean markdown code blocks if the LLM outputted them anyway
            if raw_text.startswith("```"):
                # strip code block syntax
                raw_text = re.sub(r"^```(?:json)?\n", "", raw_text)
                raw_text = re.sub(r"\n```$", "", raw_text)
                raw_text = raw_text.strip()

            parsed_json = json.loads(raw_text)
            
            # Basic validation
            if "category" in parsed_json and "sentiment" in parsed_json:
                return parsed_json
                
        except Exception as e:
            logger.warning(f"LLM generation attempt {attempt+1} failed: {e}")
            time.sleep(0.5)

    logger.error("All LLM classification retries failed. Falling back to rule-based classification.")
    return _mock_llm_classify(sender, subject, body, thread_history, rag_context)


def _mock_llm_classify(
    sender: str,
    subject: str,
    body: str,
    thread_history: List[Dict[str, Any]],
    rag_context: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """Rule-based mock classifier that mimics LLM decisions and generates realistic outputs."""
    from backend.app.intelligence.heuristics import run_heuristic_checks
    heuristics = run_heuristic_checks(subject, body, sender)
    
    body_lower = body.lower()
    subject_lower = subject.lower()
    
    # 1. Determine Category
    category = "Inquiry"
    reason = "Email parsed as general inquiry"
    
    if "SECURITY" in heuristics["flags"]:
        category = "Spam" if "SPAM" in heuristics["flags"] else "Security"
        reason = "Flagged as critical security alarm"
    elif "GDPR" in heuristics["flags"]:
        category = "Compliance"
        reason = "Detected GDPR Article 20 data portability request"
    elif "LEGAL" in heuristics["flags"]:
        category = "Legal"
        reason = "Formal legal dispute indicators detected in body text"
    elif "REFUND" in heuristics["flags"]:
        category = "Billing"
        reason = "Request concerns financial refunds and billing exceptions"
    elif "BILLING" in heuristics["flags"]:
        category = "Billing"
        reason = "Email mentions invoices or transaction histories"
    elif "COMPLAINT" in heuristics["flags"]:
        category = "Complaint"
        reason = "Negative user experience indicators found in body"
    elif "URGENT" in heuristics["flags"] and "P0" in body_lower:
        category = "Bug Report"
        reason = "Indicated system down outage incident"

    # 2. Determine Urgency
    urgency = heuristics["priority"]
    
    # 3. Determine Sentiment
    sentiment = "Neutral"
    sentiment_score = 0.0
    if "COMPLAINT" in heuristics["flags"] or "SECURITY" in heuristics["flags"]:
        sentiment = "Negative"
        sentiment_score = -0.8
    elif "REFUND" in heuristics["flags"]:
        sentiment = "Mixed"
        sentiment_score = -0.3
    elif "love the product" in body_lower or "perfect" in body_lower:
        sentiment = "Positive"
        sentiment_score = 0.8

    # 4. Extract Entities
    order_ids = re.findall(r"#\d{5,8}", body)
    ticket_ids = re.findall(r"ticket\s*#\d{4,6}", body_lower)
    monetary_amounts = re.findall(r"\$\d+(?:\.\d{2})?", body)
    
    # 5. Determine dynamic confidence score and human review requirements
    # Generate a deterministic but dynamic score between 0.75 and 0.95 based on text contents
    hash_val = sum(ord(c) for c in (subject + body))
    confidence = round(0.75 + (hash_val % 21) / 100.0, 2)
    
    # Specific keywords trigger low confidence to test the Human-in-the-Loop gate
    if any(k in body_lower for k in ["ambiguous", "not sure", "conflicting", "confused"]):
        confidence = 0.65

    requires_human = False
    if category in ["Legal", "Compliance"] or urgency == "Critical" or "SECURITY" in heuristics["flags"] or confidence < 0.70:
        requires_human = True
        
    # 6. Draft suggested reply citing policy context
    suggested_reply = "Thank you for reaching out. We are reviewing your request."
    if category == "Billing" and "refund" in body_lower:
        suggested_reply = "Hi, thank you for reaching out. Per our [refund_policy.md], subscriptions are eligible for refunds if cancelled within our standard 14-day window. We are reviewing your transaction details."
    elif category == "Compliance" and "gdpr" in body_lower:
        suggested_reply = "Hello, we have received your GDPR Article 20 request. Per our [compliance_faq.md], we compile data portability requests within the statutory 30-day window. Our legal team is validating your identity details."
    elif "SLA" in body or "sla" in subject_lower:
        suggested_reply = "Thank you for your feedback. We have received your outage report. Per our [sla_policy.md], uptime guarantees are 99.9%, and credit calculations yield a 10% credit for every 30 minutes of unscheduled downtime. We are compiling the root cause analysis (RCA)."

    return {
        "category": category,
        "sentiment": sentiment,
        "sentiment_score": sentiment_score,
        "urgency": urgency,
        "requires_human": requires_human,
        "confidence": confidence,
        "reason": reason,
        "suggested_reply": suggested_reply,
        "detected_entities": {
            "order_ids": [oid.strip("#") for oid in order_ids],
            "ticket_ids": ticket_ids,
            "monetary_amounts": monetary_amounts,
            "deadlines": [],
            "products_mentioned": []
        }
    }
