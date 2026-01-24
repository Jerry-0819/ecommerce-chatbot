import uuid

def create_ticket(summary: str, user_message: str, priority: str = "normal") -> dict:
    ticket_id = "TKT-" + uuid.uuid4().hex[:10].upper()
    return {"ok": True, "ticket_id": ticket_id, "priority": priority, "summary": summary}
