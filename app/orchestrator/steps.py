from orchestrator.context_state import WorkflowState
from models.inference import GroqInferenceClient
from retrieval.semantic_search import SemanticRetriever
from escalation.ticket_manager import generate_support_ticket

inference_api = GroqInferenceClient()
retriever_api = SemanticRetriever()

def analyze_user_intent(state: WorkflowState) -> WorkflowState:
    query = state.get("user_message", "")
    analysis_result = inference_api.determine_intent(query)
    
    state["detected_intent"] = analysis_result.get("intent", "unknown")
    state["next_action"] = analysis_result.get("route", "answer")
    return state

def fetch_relevant_context(state: WorkflowState) -> WorkflowState:
    if state.get("next_action") != "answer":
        return state
        
    blocks = retriever_api.fetch_for_session(state.get("session_tracker", ""), state.get("user_message", ""))
    state["fetched_blocks"] = blocks
    
    unique_sources = set()
    for block in blocks:
        src = block["metadata"].get("document_source", "unknown")
        page = block["metadata"].get("page_number", "?")
        unique_sources.add(f"{src} (Page {page})")
    
    state["citation_sources"] = list(unique_sources)
    return state

def validate_fetched_context(state: WorkflowState) -> WorkflowState:
    if state.get("next_action") != "answer":
        return state
        
    blocks = state.get("fetched_blocks", [])
    if not blocks:
        state["has_valid_context"] = False
        state["next_action"] = "fallback"
        return state
        
    combined_context = "\n\n".join([b["content"] for b in blocks])
    is_valid = inference_api.validate_context(state.get("user_message", ""), combined_context)
    
    state["has_valid_context"] = is_valid
    if not is_valid:
        state["next_action"] = "fallback"
        
    return state

def synthesize_response(state: WorkflowState) -> WorkflowState:
    if state.get("next_action") != "answer" or not state.get("has_valid_context"):
        return state
        
    combined_context = "\n\n".join([b["content"] for b in state.get("fetched_blocks", [])])
    final_answer = inference_api.produce_answer(state.get("user_message", ""), combined_context)
    
    state["generated_draft"] = final_answer
    state["system_reply"] = final_answer
    return state

def trigger_clarification(state: WorkflowState) -> WorkflowState:
    clarification_msg = inference_api.request_clarification(state.get("user_message", ""))
    state["system_reply"] = clarification_msg
    return state

def execute_fallback(state: WorkflowState) -> WorkflowState:
    state["system_reply"] = "I apologize, but I cannot find sufficient information in the provided documents to confidently answer your inquiry."
    return state

def trigger_escalation(state: WorkflowState) -> WorkflowState:
    state["needs_escalation"] = True
    generate_support_ticket(state)
    state["system_reply"] = "I have escalated your request to a human support agent. They will review your ticket and get back to you shortly."
    return state
