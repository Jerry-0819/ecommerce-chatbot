from core.config import settings
from services.repositories import InMemoryProductRepository

_repo = InMemoryProductRepository()

def get_product(product_id: int) -> dict:
    product = _repo.get(product_id)
    if not product:
        return {"error": f"Product {product_id} not found"}
    return {
        "product_id": product.product_id,
        "name": product.name,
        "price": product.price,
        "stock": product.stock,
        "coupon": product.coupon,
    }

def get_product_info(product_id: str) -> dict:
    try:
        pid = int(product_id)
    except Exception:
        return {"ok": False, "error": "Invalid product_id. Use a numeric product id like 1 or 2."}

    data = get_product(pid)
    if "error" in data:
        return {"ok": False, "error": data["error"]}

    return {"ok": True, **data}