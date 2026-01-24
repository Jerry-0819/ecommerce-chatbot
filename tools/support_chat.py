import os
from core.config import settings
from datetime import timedelta
from services.memory_store import PostgresMemoryStore
from services.agent import CustomerServiceAgent

from tools.orders import get_order, get_order_status
from tools.returns import create_return_request, get_return_status
from tools.products import get_product_info


_agent = CustomerServiceAgent()

def chat(session_id: str, message: str, mode: str, k: int, model: str) -> dict:
    mem = PostgresMemoryStore(
        dsn=os.environ["DATABASE_URL"],
        ttl=timedelta(days=7),
    )
    mem.append(session_id, "user", message)

    lower = message.lower().strip()

    if lower.startswith("order "):
        parts = lower.split()
        if len(parts) >= 3 and parts[1] in {"get", "status"}:
            try:
                order_id = int(parts[2])
            except ValueError:
                result = {"error": "Invalid order id. Use a number like 1024."}
                mem.append(session_id, "assistant", str(result))
                return {"type": "order", "result": result}
            result = get_order(order_id) if parts[1] == "get" else get_order_status(order_id)
            mem.append(session_id, "assistant", str(result))
            return {"type": "order", "result": result}

    if lower.startswith("return "):
        parts = message.split()
        if len(parts) >= 3 and parts[1].lower() == "status":
            rma_id = parts[2]
            result = get_return_status(rma_id)
            mem.append(session_id, "assistant", str(result))
            return {"type": "return_status", "result": result}

        if len(parts) >= 3 and parts[1].lower() == "create":
            try:
                order_id = int(parts[2])
            except ValueError:
                result = {"error": "Invalid order id. Use a number like 1024."}
                mem.append(session_id, "assistant", str(result))
                return {"type": "return_create", "result": result}
            reason = " ".join(parts[3:]).strip() or "not_needed"
            result = create_return_request(order_id, reason)
            mem.append(session_id, "assistant", str(result))
            return {"type": "return_create", "result": result}

    if lower.startswith("product "):
        parts = lower.split()
        if len(parts) == 2:
            try:
                product_id = int(parts[1])
            except ValueError:
                result = {"error": "Invalid product id. Use a number like 1."}
                mem.append(session_id, "assistant", str(result))
                return {"type": "product", "result": result}
            result = get_product_info(product_id)
            mem.append(session_id, "assistant", str(result))
            return {"type": "product", "result": result}

    history = mem.load(session_id)
    messages = [{"role": x["role"], "content": x["content"]} for x in history]

    final_text, _trace = _agent.run(messages)

    mem.append(session_id, "assistant", final_text)
    return {"type": "agent", "answer": final_text}
