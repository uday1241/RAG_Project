# Technical Implementation Documentation: Enterprise RAG Core

## 1. Introduction
**Concept: Retrieval-Augmented Generation (RAG)**
RAG bridges the gap between static LLMs and dynamic, proprietary data. By vectorizing internal documents and performing semantic search at query time, the system can inject highly relevant facts into the LLM's prompt window. This approach grounds the model's output, significantly increasing accuracy and preventing the generation of fabricated information.

**Business Value:**
This implementation serves as a Tier-1 support automation system. It directly resolves user inquiries based strictly on uploaded policy documents and manuals. If it encounters ambiguous or complex scenarios, it gracefully escalates the issue to human agents, ensuring continuous customer satisfaction and reducing agent workload.

## 2. Structural Paradigm
The codebase has been refactored into a Domain-Driven Design (DDD) structure within the `src/` directory. This modularity ensures that components like the vector database (`retrieval/vector_db.py`) or the LLM provider (`models/inference.py`) can be swapped out with minimal impact on the overarching orchestrator logic.

## 3. Key Design Decisions & Optimizations
*   **Granular Text Chunking:** We utilize a 1000-character chunk size with a 200-character overlap (`src/ingestion/text_splitter.py`). This specific configuration ensures that paragraph-level context is maintained while keeping the vector embeddings sharp and distinct.
*   **Lightweight Local Embeddings:** The use of `all-MiniLM-L6-v2` via HuggingFace allows for entirely local, CPU-bound embedding generation. This avoids API latency during the ingestion phase and ensures data privacy for sensitive internal documents.
*   **Strict Prompt Engineering:** The system uses distinct prompts for different tasks (`src/models/prompt_templates.py`). The Intent Analyzer prompt demands strict JSON output, while the Context Evaluator demands a binary TRUE/FALSE response, allowing the Python application logic to reliably route the workflow.

## 4. State Machine Orchestration (LangGraph)
Unlike standard linear chains (e.g., typical LangChain LCEL), this system uses LangGraph to construct a state machine (`src/orchestrator/workflow.py`).
*   **State Management:** The `WorkflowState` acts as a shared memory object passed between nodes.
*   **Observability:** Because the execution happens in discrete steps (intent -> fetch -> validate -> synthesize), debugging a bad response is straightforward. We can inspect the state at any point to see if the failure was due to bad retrieval or bad generation.

## 5. The "Hallucination" Defense Mechanism
A critical feature of this system is the Context Validation step.
1.  **Retrieval Limitation:** Semantic search will *always* return the closest matching text, even if it's completely irrelevant.
2.  **LLM Gatekeeper:** Before generating an answer, the `validate_context` node explicitly asks the LLM: *"Does this fetched text contain the answer to the user's question?"*
3.  **Fallback Protocol:** If the LLM returns FALSE, the orchestrator triggers the `execute_fallback` node, which safely informs the user that the information is missing. This strictly limits hallucination risks.

## 6. Tier-2 Escalation Architecture
The `TicketManager` (`src/escalation/ticket_manager.py`) provides an integrated Human-in-the-Loop (HITL) capability.
*   When the intent analyzer detects user frustration or complex phrasing, it routes to the `escalate` node.
*   The system creates a UUID-tracked JSON record representing a support ticket.
*   The frontend interface reads this datastore to provide a management dashboard for support agents, allowing them to review the context and close the ticket.

## 7. Operational Challenges & Mitigation
*   **Inference Latency:** Multi-step orchestration requires 2-3 separate LLM API calls per query. To mitigate latency, we utilize the Groq API (running Llama 3.1 8B), which leverages LPU technology to generate tokens at ultra-high speeds, reducing overall wait times to acceptable conversational levels.
*   **Context Window Limits:** By restricting retrieval to the Top-8 chunks (`MAX_RETRIEVAL_RESULTS`), we ensure the prompt size remains comfortably within the model's context window, optimizing cost and attention mechanisms.

## 8. Testing Strategy
*   **Testing Approach:** Integration testing of the LangGraph state machine ensures that conditional routing logic behaves deterministically. Unit testing is applied to the parsing and chunking modules.
*   **Sample Queries used for validation:**
    *   *Direct Policy Request:* "What is the return window for defective items?" -> *Expected: Fetches context and synthesizes answer.*
    *   *Vague Request:* "Tell me more about it." -> *Expected: Routes to clarification node.*
    *   *Out of Scope:* "What is the distance to the moon?" -> *Expected: Context validation fails, routes to fallback node.*
    *   *Frustrated User:* "I want to talk to a manager immediately." -> *Expected: Routes to escalation node and creates a ticket.*

## 9. Future Enhancements
*   **Multi-Document Support & Global Indexing:** Transition from session-based ChromaDB collections to a global index, filtering vectors dynamically using metadata tags.
*   **Feedback Loop:** Integrate a thumbs up/down UI element on responses to log LLM performance and identify problematic source documents.
*   **Memory Integration:** Inject LangChain's `ConversationBufferMemory` into the `WorkflowState` to support multi-turn conversational context rather than single-shot queries.
*   **Cloud Deployment:** Migrate from a local Streamlit instance to a containerized Docker application hosted on Google Cloud Run or AWS ECS for high availability.

## 10. Deployment & Execution
To execute the application:
1. Ensure the `.env` file contains a valid `GROQ_API_KEY`.
2. Run the entry point: `python src/run.py`
3. The Streamlit UI will launch, providing both the end-user chat interface and the administrative control panel for document ingestion and ticket management.
