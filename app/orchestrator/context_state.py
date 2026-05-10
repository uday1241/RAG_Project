from typing import TypedDict, List, Dict, Any, Optional

class WorkflowState(TypedDict, total=False):
    session_tracker: str
    active_documents: List[str]
    user_message: str
    normalized_message: str
    detected_intent: str
    fetched_blocks: List[Dict[str, Any]]
    has_valid_context: bool
    generated_draft: str
    confidence_level: float
    next_action: str
    needs_escalation: bool
    escalation_details: str
    agent_resolution: Optional[str]
    system_reply: str
    citation_sources: List[str]
    process_error: Optional[str]
