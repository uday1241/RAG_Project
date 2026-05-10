import json
import os
import uuid
from typing import Dict, Any
from core.settings import config

TICKETS_FILE = os.path.join(config.DOC_UPLOAD_DIR, "support_tickets.json")

def generate_support_ticket(workflow_data: Dict[str, Any]) -> str:
    """
    Simulates sending an escalation ticket to a human support queue.
    """
    ticket_uuid = str(uuid.uuid4())
    
    new_ticket = {
        "ticket_uuid": ticket_uuid,
        "message": workflow_data.get("user_message"),
        "intent": workflow_data.get("detected_intent"),
        "confidence": workflow_data.get("confidence_level", 0.0),
        "reason": workflow_data.get("escalation_details", "System Escalation Triggered"),
        "current_status": "open",
        "agent_response": None
    }
    
    existing_tickets = []
    if os.path.exists(TICKETS_FILE):
        with open(TICKETS_FILE, "r") as file_handle:
            try:
                existing_tickets = json.load(file_handle)
            except json.JSONDecodeError:
                pass
                
    existing_tickets.append(new_ticket)
    with open(TICKETS_FILE, "w") as file_handle:
        json.dump(existing_tickets, file_handle, indent=2)
        
    return ticket_uuid
