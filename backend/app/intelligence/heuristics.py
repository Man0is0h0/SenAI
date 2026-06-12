import re
from typing import Dict, Any

def run_heuristic_checks(subject: str, body: str, sender: str) -> Dict[str, Any]:
    """
    Scans the email subject, body, and sender address for operational keywords
    and security triggers. Completes in sub-10ms.
    """
    subject_lower = subject.lower()
    body_lower = body.lower()
    sender_lower = sender.lower()
    
    combined_text = f"{subject_lower} \n {body_lower}"
    
    flags = []
    priority = "Low"
    security_risk = False
    
    # 1. Internal Filter check
    if "@internal.com" in sender_lower or "@mycompany.com" in sender_lower:
        flags.append("INTERNAL")
        
    # 2. Spam Detection Check
    spam_patterns = [
        r"seo\s+boost", r"marketing\s+guru", r"nigerian\s+prince", r"front\s+page\s+of\s+google",
        r"inherit\s+of\s+\$\d+", r"wealth-transfer", r"click\s+here\s+to\s+claim", r"collab\s+opportunity"
    ]
    if any(re.search(pat, combined_text) for pat in spam_patterns):
        flags.append("SPAM")
        priority = "Low"

    # 3. Security Risk / Ransomware Check (High priority)
    security_patterns = [
        r"ransomware", r"exfiltrate", r"wallet\s+[a-za-z0-9]{20,}", r"\bbtc\b", r"suspicious\s+login",
        r"unauthorized\s+access", r"hacked", r"anonymous\s+collective"
    ]
    if any(re.search(pat, combined_text) for pat in security_patterns):
        flags.append("SECURITY")
        security_risk = True
        priority = "Critical"

    # 4. GDPR Portability & Deletion Check
    gdpr_patterns = [
        r"gdpr", r"article\s+20", r"portability", r"right\s+to\s+erasure", r"delete\s+my\s+personal\s+data",
        r"export\s+my\s+data"
    ]
    if any(re.search(pat, combined_text) for pat in gdpr_patterns):
        flags.append("GDPR")
        if priority != "Critical":
            priority = "High"

    # 5. Legal Threats Check
    legal_patterns = [
        r"cease\s+and\s+desist", r"trademark\s+infringement", r"legal\s+action", r"formal\s+notice",
        r"our\s+legal\s+team", r"court\s+proceeding", r"legal\s+review", r"sla\s+breach"
    ]
    if any(re.search(pat, combined_text) for pat in legal_patterns):
        flags.append("LEGAL")
        if priority not in ["Critical"]:
            priority = "High"

    # 6. Refund Checks
    refund_patterns = [
        r"refund", r"money\s+back", r"chargeback", r"billing\s+dispute"
    ]
    if any(re.search(pat, combined_text) for pat in refund_patterns):
        flags.append("REFUND")
        if priority not in ["Critical", "High"]:
            priority = "Medium"

    # 7. Billing Issues Check
    billing_patterns = [
        r"invoice", r"billing", r"charged", r"payment\s+failed", r"overdue", r"subscription\s+renew"
    ]
    if any(re.search(pat, combined_text) for pat in billing_patterns):
        flags.append("BILLING")
        if priority not in ["Critical", "High", "Medium"]:
            priority = "Medium"

    # 8. High Urgency Alert Checks
    urgency_patterns = [
        r"p0", r"production\s+down", r"critical\s+bug", r"crash", r"server\s+error\s+500", r"\burgent\b"
    ]
    if any(re.search(pat, combined_text) for pat in urgency_patterns):
        flags.append("URGENT")
        if priority not in ["Critical"]:
            priority = "High" if "SECURITY" not in flags else "Critical"

    # 9. Complaint check
    complaint_patterns = [
        r"extremely\s+unhappy", r"unacceptable", r"worst\s+experience", r"nonexistent\s+support",
        r"cancel(?:ling)?\s+my\s+subscription", r"stills?\s+no\s+reply", r"zero\s+response", r"no\s+response",
        r"negative\s+reviews?"
    ]
    if any(re.search(pat, combined_text) for pat in complaint_patterns):
        flags.append("COMPLAINT")
        if priority not in ["Critical", "High"]:
            priority = "Medium"

    return {
        "flags": flags,
        "priority": priority,
        "security_risk": security_risk
    }
