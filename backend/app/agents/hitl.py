import logging
from typing import Dict, Any

logger = logging.getLogger("hitl_gate")

def evaluate_hitl_requirements(state: Dict[str, Any]) -> bool:
    """
    Evaluates human-in-the-loop (HITL) conditions on the agent execution state.
    Returns True if manual approval is required, False if auto-actions are permitted.
    """
    classification = state.get("classification") or {}
    contact_profile = state.get("contact_profile") or {}
    
    category = classification.get("category", "Inquiry")
    confidence = classification.get("confidence", 1.0)
    requires_human_flag = classification.get("requires_human", False)
    
    # Extract contact status and churn probability
    status = contact_profile.get("status", "Active")
    churn_risk = contact_profile.get("churn_risk_score", 0.0)
    
    logger.info(
        f"Evaluating HITL gate: Category={category}, Confidence={confidence}, "
        f"ContactStatus={status}, ChurnRisk={churn_risk}"
    )

    # 1. Category-based checks (Legal, GDPR, Compliance, Security)
    high_stakes_categories = ["Legal", "Compliance", "Security"]
    if category in high_stakes_categories:
        logger.warning(
            f"HITL triggered: High-stakes classification category: {category}"
        )
        return True

    # 2. Low Confidence Check (confidence < 0.70)
    if confidence < 0.70:
        logger.warning(
            f"HITL triggered: Classification confidence score {confidence} is below 0.70 safety limit."
        )
        return True

    # 3. Explicit Model Flag Check
    if requires_human_flag:
        logger.warning(
            "HITL triggered: Classification model explicitly requested human review."
        )
        return True

    # 4. VIP Churn Risk Trigger Check
    # Triggers if the customer is marked VIP or has a high churn risk score >= 0.40
    if status == "VIP" and churn_risk >= 0.40:
        logger.warning(
            f"HITL triggered: VIP churn alert. Contact status: VIP, Churn risk: {churn_risk}"
        )
        return True
        
    if churn_risk >= 0.60:
        logger.warning(
            f"HITL triggered: Critical churn risk probability: {churn_risk}"
        )
        return True

    # Auto-action approved if no rules trigger
    logger.info("HITL gate passed. Auto-reply actions permitted.")
    return False
