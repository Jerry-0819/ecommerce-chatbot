from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class Order:
    order_id: int
    status: str
    tracking: str | None = None
    eta_days: int | None = None
    delivered_at: str | None = None
    message: str | None = None


@dataclass(frozen=True, slots=True)
class ReturnRequest:
    rma_id: str
    order_id: int
    reason: str
    status: str
    message: str | None = None


@dataclass(frozen=True, slots=True)
class Product:
    product_id: int
    name: str
    price: float
    stock: int
    coupon: str | None = None


class OrderRepository(Protocol):
    def get(self, order_id: int) -> Order | None: ...


class ReturnRepository(Protocol):
    def create(self, order_id: int, reason: str) -> ReturnRequest: ...
    def get(self, rma_id: str) -> ReturnRequest | None: ...


class ProductRepository(Protocol):
    def get(self, product_id: int) -> Product | None: ...


class InMemoryOrderRepository:
    def __init__(self):
        self._orders: dict[int, Order] = {
        10001: Order(order_id=10001, status="processing", eta_days=2),
        10002: Order(order_id=10002, status="shipped", tracking="SF123456789"),
        10003: Order(order_id=10003, status="delivered", delivered_at="2025-12-10"),
        }

    def get(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)


class InMemoryReturnRepository:
    def __init__(self):
        self._by_rma: dict[str, ReturnRequest] = {}
        self._counter = 1

    def create(self, order_id: int, reason: str) -> ReturnRequest:
        rma_id = f"RMA-{self._counter:05d}"
        self._counter += 1
        rr = ReturnRequest(
            rma_id=rma_id,
            order_id=order_id,
            reason=reason,
            status="created",
        )
        self._by_rma[rma_id] = rr
        return rr

    def get(self, rma_id: str) -> ReturnRequest | None:
        return self._by_rma.get(rma_id)


class InMemoryProductRepository:
    def __init__(self):
        self._products: dict[int, Product] = {
            1: Product(product_id=1, name="Wireless Mouse", price=25.99, stock=100, coupon="MOUSE10"),
            2: Product(product_id=2, name="Mechanical Keyboard", price=79.99, stock=50),
        }

    def get(self, product_id: int) -> Product | None:
        return self._products.get(product_id)
