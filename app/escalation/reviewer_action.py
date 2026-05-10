import json
import os
from typing import Dict, List
from escalation.ticket_manager import TICKETS_FILE

def fetch_open_tickets() -> List[Dict]:
    if not os.path.exists(TICKETS_FILE):
        return []
    with open(TICKETS_FILE, "r") as file_handle:
        try:
            return json.load(file_handle)
        except json.JSONDecodeError:
            return []

def mark_ticket_resolved(ticket_uuid: str, resolution_note: str):
    all_tickets = fetch_open_tickets()
    for ticket in all_tickets:
        if ticket["ticket_uuid"] == ticket_uuid:
            ticket["current_status"] = "resolved"
            ticket["agent_response"] = resolution_note
            break
            
    with open(TICKETS_FILE, "w") as file_handle:
        json.dump(all_tickets, file_handle, indent=2)
