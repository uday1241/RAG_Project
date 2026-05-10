# Enterprise Support RAG System

A realistic AI customer support assistant powered by LangGraph, allowing users to upload specific PDFs dynamically at runtime and query them seamlessly using a context-aware Retrieval-Augmented Generation (RAG) system. No fixed local PDFs; everything is dynamic and workspace-isolated.

## Capabilities
- **Dynamic User Uploads**: Upload one or multiple PDFs at runtime.
- **Isolated Context Sessions**: Answers use only the currently active uploaded documents. ChromaDB collections are created dynamically per session ID.
- **LangGraph Orchestration**: Robust workflow routing.
- **Trust-Aware Generation**: Fallback mechanisms prevent hallucinations outside of the uploaded contexts.
- **HITL Architecture**: Automated requests for clarification on vague inputs and structured escalation for complex issues. Features a mock Human Reviewer dashboard in Streamlit.
- **Streamlit GUI**: Interactive and easy to use.

## Folder Structure
```
project_root/
├── app/
│   ├── core/ (Configuration, logging, errors)
│   ├── docs/ (Architectural documentation)
│   ├── escalation/ (HITL Ticket Manager)
│   ├── frontend/ (Streamlit Interface)
│   ├── ingestion/ (PDF Parsing & Chunking)
│   ├── models/ (Groq Inference & Prompts)
│   ├── orchestrator/ (LangGraph logic)
│   ├── retrieval/ (ChromaDB & Embeddings)
│   └── run.py (Execution Entrypoint)
├── requirements.txt
└── README.md
```

## Setup & Run

1. **Install Requirements:**
```bash
pip install -r requirements.txt
```

2. **Set Environment Variables:**
Create an `.env` file in the root or `app/` directory and assign your `GROQ_API_KEY`.

3. **Start the Application:**
Run the Streamlit wrapper via the main script:
```bash
python app/run.py
```

## BY P.Uday kumar
