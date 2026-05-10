from orchestrator.context_state import WorkflowState

def determine_route(state: WorkflowState) -> str:
    """
    Decides the next step after intent analysis.
    """
    action = state.get("next_action", "answer")
    if action in ["answer", "clarify", "escalate"]:
        return action
    return "answer"

def determine_generation(state: WorkflowState) -> str:
    """
    Decides whether to generate an answer or use the fallback based on context validation.
    """
    if state.get("has_valid_context"):
        return "generate"
    return "fallback"
