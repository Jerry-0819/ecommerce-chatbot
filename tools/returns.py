from services.repositories import InMemoryReturnRepository

_repo = InMemoryReturnRepository()

def create_return_request(order_id: int, reason: str) -> dict:
    rr = _repo.create(order_id=order_id, reason=reason)
    return {
        "rma_id": rr.rma_id,
        "order_id": rr.order_id,
        "reason": rr.reason,
        "status": rr.status,
        "message": (
            f"Return request {rr.rma_id} created successfully. "
            f"Please return the item within 7 days according to the instructions in the email. "
            f"Once the warehouse receives the return, the refund will be processed automatically."
        )
    }

def get_return_status(rma_id: str) -> dict:
    rr = _repo.get(rma_id)
    if not rr:
        return {"error": f"Return request {rma_id} not found"}
    return {"rma_id": rr.rma_id, "order_id": rr.order_id, "status": rr.status}
