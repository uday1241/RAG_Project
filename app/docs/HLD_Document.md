# High-Level Architecture Design (HLD): Enterprise RAG Core System

## 1. System Overview
**Problem Definition:**
Organizations face challenges managing vast amounts of unstructured internal data, leading to delayed information retrieval for support queries. Traditional keyword-based search is often inadequate for complex, context-dependent questions.

**Scope of the System:**
The **Enterprise RAG Core System** provides an intelligent, context-aware retrieval and generation mechanism. It ingests PDF-based knowledge assets, processes them into high-dimensional vector representations, and handles user queries through a multi-step orchestration workflow. It features an automated escalation protocol (Tier-2 Support Queue) to route unanswerable or complex queries to human agents seamlessly.

## 2. Architecture Diagram
```mermaid
graph TD
    User([Support Interface - Streamlit]) -->|Upload Documents| Parser[Document Parser Pipeline]
    Parser -->|Raw Content| Splitter[Semantic Text Splitter]
    Splitter -->|Data Blocks| Embedder[HuggingFace Embeddings]
    Embedder -->|Vectors| DB[(Chroma Vector Database)]
    
    User -->|Submit Inquiry| Orchestrator[Workflow Orchestrator]
    Orchestrator -->|Analyze Intent| IntentAnalysis[Intent Classifier Node]
    
    IntentAnalysis -->|Action: Answer| Fetcher[Semantic Retriever]
    Fetcher --> DB
    DB -->|Relevant Blocks| Validator[Context Validation Engine]
    Validator -->|Valid Context| Generator[Inference Client - Groq/Llama3]
    Validator -->|Invalid Context| Fallback[Fallback Response Generator]
    
    IntentAnalysis -->|Action: Clarify| Clarifier[Clarification Agent]
    IntentAnalysis -->|Action: Escalate| TicketMgr[Ticket Manager System]
    
    Generator --> User
    Clarifier --> User
    Fallback --> User
    TicketMgr --> User
```

## 3. Core Component Description

*   **Ingestion Engine:** 
    *   `PDFDocumentLoader`: Extracts raw text from uploaded files using `pypdf`.
    *   `SemanticChunker`: Divides large documents into 1000-character blocks (with 200 overlap) to maintain contextual integrity.
*   **Retrieval Engine:** 
    *   `EmbeddingEngine`: Uses `all-MiniLM-L6-v2` to vectorize text.
    *   `ChromaDatabaseHandler`: Manages persistent storage and querying of vector data.
    *   `SemanticRetriever`: Exposes a simplified search API to fetch the most relevant data blocks.
*   **Inference Engine:** 
    *   `GroqInferenceClient`: Interfaces with the Groq API (running `llama-3.1-8b-instant`) to perform high-speed NLP tasks (intent detection, context validation, answer synthesis).
*   **Workflow Orchestrator:** 
    *   A state machine built on `LangGraph` that passes a `WorkflowState` dictionary through various processing nodes (`steps.py`), directed by dynamic routing functions (`decision_logic.py`).
*   **Escalation Protocol:** 
    *   `TicketManager`: Simulates a Tier-2 support desk. When the AI fails or the user requests a human, it creates a persistent ticket in `support_tickets.json` for agent review.

## 4. Data Flow Lifecycle
1.  **Ingestion:** PDF → `extract_content()` → `process_documents()` → Vectorized and stored in ChromaDB under a unique session tracker ID.
2.  **Inquiry Processing:**
    *   User inputs a question.
    *   **Intent Analysis:** The orchestrator classifies the intent and sets the `next_action` (answer, clarify, escalate).
    *   **Retrieval & Validation:** If an answer is expected, the system fetches relevant blocks. The validation engine checks if the fetched text actually contains the answer.
    *   **Generation:** If valid, the system generates a synthesized response. If not, it executes a fallback response to prevent hallucination.

## 5. Technology Stack Selection
*   **ChromaDB:** Selected for its embedded nature, eliminating the need for external database infrastructure while providing robust vector search.
*   **LangGraph Orchestration:** Chosen over standard linear pipelines to allow for cyclical logic, conditional routing, and strict state management.
*   **Groq API & Llama 3:** Groq's LPU architecture provides industry-leading inference speed, which is critical for real-time chat applications. Llama 3 offers strong reasoning capabilities.
*   **Streamlit:** Enables rapid development of the agent dashboard and user interface.

## 6. Scalability & Future-Proofing
*   **Database:** The current setup uses local ChromaDB. For enterprise scaling, this module can be swapped with a cloud-native vector store (e.g., Pinecone, Milvus) without affecting the orchestrator.
*   **Throughput:** The asynchronous nature of API calls allows the system to handle multiple concurrent user sessions, provided the UI is deployed on a robust application server (e.g., Dockerized on AWS Fargate).
