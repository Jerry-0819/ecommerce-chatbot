from core.config import settings
from services.repositories import InMemoryOrderRepository

_repo = InMemoryOrderRepository()

def get_order(order_id: int) -> dict:
    order = _repo.get(order_id)
    if not order:
        return {"error": f"Order {order_id} not found"}
    return {"order_id": order.order_id, "status": order.status, "tracking": order.tracking}

def get_order_status(order_id: str) -> dict:
    oid = order_id
    if oid.upper().startswith("ORD-"):
        return {"found": False, "order_id": order_id, "message": "Order format ORD-* is not supported in this demo."}

    try:
        order_int = int(oid)
    except Exception:
        return {"found": False, "order_id": order_id, "message": "Invalid order id format."}

    data = get_order(order_int) 
    if "error" in data:
        return {"found": False, "order_id": order_id, "message": data["error"]}

    return {
        "found": True,
        "order_id": order_id,
        "status": data.get("status"),
        "tracking": data.get("tracking"),
    }