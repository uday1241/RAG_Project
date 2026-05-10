from langgraph.graph import StateGraph, END
from orchestrator.context_state import WorkflowState
from orchestrator.steps import (
    analyze_user_intent,
    fetch_relevant_context,
    validate_fetched_context,
    synthesize_response,
    trigger_clarification,
    execute_fallback,
    trigger_escalation
)
from orchestrator.decision_logic import determine_route, determine_generation
from core.logging_config import setup_logger

logger = setup_logger(__name__)

def compile_process_graph() -> StateGraph:
    logger.info("Assembling process graph")
    graph_builder = StateGraph(WorkflowState)

    # Register nodes
    graph_builder.add_node("analyze_intent", analyze_user_intent)
    graph_builder.add_node("fetch_context", fetch_relevant_context)
    graph_builder.add_node("validate_context", validate_fetched_context)
    graph_builder.add_node("synthesize", synthesize_response)
    graph_builder.add_node("clarify", trigger_clarification)
    graph_builder.add_node("fallback", execute_fallback)
    graph_builder.add_node("escalate", trigger_escalation)

    # Set Entry Point
    graph_builder.set_entry_point("analyze_intent")

    # Routing from Intent
    graph_builder.add_conditional_edges(
        "analyze_intent",
        determine_route,
        {
            "answer": "fetch_context",
            "clarify": "clarify",
            "escalate": "escalate"
        }
    )

    # Linear flow after fetch
    graph_builder.add_edge("fetch_context", "validate_context")

    # Routing from Validation
    graph_builder.add_conditional_edges(
        "validate_context",
        determine_generation,
        {
            "generate": "synthesize",
            "fallback": "fallback"
        }
    )

    # Terminating edges
    graph_builder.add_edge("synthesize", END)
    graph_builder.add_edge("clarify", END)
    graph_builder.add_edge("fallback", END)
    graph_builder.add_edge("escalate", END)

    return graph_builder.compile()

active_workflow = compile_process_graph()
