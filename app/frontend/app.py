import streamlit as st
import os
import uuid
import tempfile
import json
from core.settings import config
from ingestion.document_parser import PDFDocumentLoader
from ingestion.text_splitter import SemanticChunker
from retrieval.vector_db import ChromaDatabaseHandler
from orchestrator.workflow import active_workflow
from escalation.ticket_manager import TICKETS_FILE

st.set_page_config(page_title="Enterprise Support RAG", layout="wide")

@st.cache_resource
def initialize_components():
    return SemanticChunker(), ChromaDatabaseHandler()

text_chunker, db_handler = initialize_components()

if "session_tracker" not in st.session_state:
    st.session_state.session_tracker = str(uuid.uuid4())
if "active_documents" not in st.session_state:
    st.session_state.active_documents = []
if "message_history" not in st.session_state:
    st.session_state.message_history = []

st.title("🏢 Enterprise Support Interface")

with st.sidebar:
    st.header("Control Panel")
    st.write(f"Session Tracker: `{st.session_state.session_tracker}`")
    
    st.subheader("Knowledge Base Upload")
    uploaded_files = st.file_uploader(
        "Upload Source PDFs", 
        type=["pdf"], 
        accept_multiple_files=True
    )
    
    if st.button("Process & Vectorize Documents"):
        if uploaded_files:
            with st.spinner("Parsing, Semantic Chunking, and DB Upsertion..."):
                all_blocks = []
                for file_obj in uploaded_files:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                        tmp_file.write(file_obj.read())
                        tmp_path = tmp_file.name
                        
                    try:
                        extracted_pages = PDFDocumentLoader.extract_content(tmp_path, st.session_state.session_tracker, file_obj.name)
                        blocks = text_chunker.process_documents(extracted_pages)
                        all_blocks.extend(blocks)
                        if file_obj.name not in st.session_state.active_documents:
                            st.session_state.active_documents.append(file_obj.name)
                    finally:
                        os.unlink(tmp_path)
                
                if all_blocks:
                    db_handler.store_blocks(st.session_state.session_tracker, all_blocks)
                    st.success(f"Indexed {len(all_blocks)} blocks across {len(uploaded_files)} source files.")
        else:
            st.warning("No files selected for ingestion.")

    if st.button("Flush Environment"):
        db_handler.purge_tracker(st.session_state.session_tracker)
        st.session_state.active_documents = []
        st.session_state.message_history = []
        st.session_state.session_tracker = str(uuid.uuid4())
        st.success("Environment flushed. New Tracker ID active.")

    st.subheader("Tier-2 Support Queue")
    try:
        if os.path.exists(TICKETS_FILE):
             with open(TICKETS_FILE, "r") as ticket_file:
                 tickets = json.load(ticket_file)
                 open_tickets = [t for t in tickets if t["current_status"] == "open"]
                 if open_tickets:
                     st.warning(f"Active Escalations: {len(open_tickets)}")
                     for tkt in open_tickets:
                         st.write(f"**Query:** {tkt['message']}")
                         st.write(f"**Identified Intent:** {tkt['intent']}")
                         if st.button(f"Close Ticket {tkt['ticket_uuid'][:6]}", key=tkt['ticket_uuid']):
                             from escalation.reviewer_action import mark_ticket_resolved
                             mark_ticket_resolved(tkt["ticket_uuid"], "Closed by simulation agent")
                             st.success("Escalation resolved.")
                             st.rerun()
                 else:
                     st.info("Queue is empty.")
    except Exception:
        pass


st.header("Interactive Query Interface")

for msg in st.session_state.message_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("citations"):
            with st.expander("Reference Citations"):
                for cit in msg["citations"]:
                    st.write(f"- {cit}")

if query_text := st.chat_input("Enter your support inquiry here..."):
    st.session_state.message_history.append({"role": "user", "content": query_text})
    with st.chat_message("user"):
        st.markdown(query_text)

    with st.chat_message("assistant"):
        with st.spinner("Processing inquiry via Orchestrator..."):
            initial_workflow_state = {
                "session_tracker": st.session_state.session_tracker,
                "user_message": query_text,
                "active_documents": st.session_state.active_documents,
                "fetched_blocks": [],
                "citation_sources": []
            }
            
            final_state = active_workflow.invoke(initial_workflow_state)
            
            ai_reply = final_state.get("system_reply", "System error during response generation.")
            detected_intent = final_state.get("detected_intent", "Unknown")
            action_route = final_state.get("next_action", "Unknown")
            citations = final_state.get("citation_sources", [])
            
            st.markdown(ai_reply)
            
            with st.expander(f"Diagnostics (Intent: {detected_intent} | Action: {action_route})"):
                st.write("**Context Validation:**", final_state.get("has_valid_context", False))
                if citations:
                    st.write("**Retrieved Resources:**")
                    for cit in citations:
                        st.write(f"- {cit}")
                if final_state.get("needs_escalation"):
                    st.error("Escalation protocol initiated. Ticket active.")

            st.session_state.message_history.append({
                "role": "assistant",
                "content": ai_reply,
                "citations": citations
            })
