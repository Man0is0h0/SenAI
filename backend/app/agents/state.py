from typing import TypedDict, List, Dict, Any, Optional

class AgentState(TypedDict):
    # Base Email identifiers
    email_id: int
    email: Dict[str, Any]
    
    # Intelligence Layer results
    classification: Dict[str, Any]
    rag_context: List[Dict[str, Any]]
    
    # CRM Profile metadata
    contact_profile: Dict[str, Any]
    thread_history: List[Dict[str, Any]]
    
    # Reasoning trace collections (ReAct loops)
    thoughts: List[str]
    actions: List[str]
    observations: List[str]
    
    # Proposed Outputs
    draft_reply: Optional[str]
    escalation_reason: Optional[str]
    requires_human: bool
    final_action: Optional[str]  # E.g. 'Auto-Reply', 'Escalate', 'Ignored'
    
    # Next Action selectors
    next_action: Optional[str]
    next_action_inputs: Optional[Dict[str, Any]]
    
    # Loop tracking
    loop_count: int
