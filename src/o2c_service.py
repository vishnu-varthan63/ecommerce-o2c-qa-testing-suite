"""Testable Order-to-Cash business logic module for QA verification."""

from dataclasses import dataclass, field


@dataclass
class OrderSystem:
    inventory: dict[str, int] = field(default_factory=lambda: {"SKU-101": 5, "SKU-102": 0})
    reserved: dict[str, int] = field(default_factory=lambda: {"SKU-101": 0, "SKU-102": 0})
    serviceable_pins: set[str] = field(default_factory=lambda: {"600001", "560001", "400001"})
    idempotency_store: dict[str, str] = field(default_factory=dict)
    orders: dict[str, dict] = field(default_factory=dict)
    invoice_seq: int = 0

    def available_to_promise(self, sku: str) -> int:
        return self.inventory.get(sku, 0) - self.reserved.get(sku, 0)

    def lock_stock(self, sku: str, qty: int) -> tuple[bool, str]:
        if qty <= 0:
            return False, "INVALID_QTY"
        if self.available_to_promise(sku) < qty:
            return False, "OUT_OF_STOCK"
        self.reserved[sku] = self.reserved.get(sku, 0) + qty
        return True, "LOCKED"

    def release_lock(self, sku: str, qty: int) -> None:
        self.reserved[sku] = max(0, self.reserved.get(sku, 0) - qty)

    def is_pin_serviceable(self, pin: str) -> bool:
        return len(pin) == 6 and pin.isdigit() and pin in self.serviceable_pins

    def submit_order(
        self,
        idempotency_key: str,
        sku: str,
        qty: int,
        pin: str,
        payment_mode: str,
        amount: float,
        fraud_score: int,
        b2b_credit_left: float | None = None,
    ) -> dict:
        if idempotency_key in self.idempotency_store:
            existing_id = self.idempotency_store[idempotency_key]
            return {"duplicate": True, "order_id": existing_id, "status": self.orders[existing_id]["status"]}

        if not self.is_pin_serviceable(pin):
            raise ValueError("UNSERVICEABLE_PIN")

        ok, msg = self.lock_stock(sku, qty)
        if not ok:
            raise ValueError(msg)

        # Rule Engine evaluation
        reason = None
        if b2b_credit_left is not None and amount > b2b_credit_left:
            status, reason = "EXCEPTION_HOLD", "CREDIT_LIMIT"
        elif fraud_score >= 40:
            status, reason = "EXCEPTION_HOLD", "FRAUD_RISK"
        elif payment_mode == "COD" and amount >= 10000:
            status, reason = "EXCEPTION_HOLD", "HIGH_COD"
        elif payment_mode == "PREPAID" and amount < 25000 and fraud_score < 40:
            status = "READY_FOR_WMS"
        else:
            status, reason = "EXCEPTION_HOLD", "HIGH_VALUE"

        order_id = f"ORD-{len(self.orders) + 1:05d}"
        self.idempotency_store[idempotency_key] = order_id
        self.orders[order_id] = {
            "sku": sku,
            "qty": qty,
            "payment_mode": payment_mode,
            "amount": amount,
            "status": status,
            "reason": reason,
            "refund_triggered": False,
            "invoice_no": None,
        }
        return {"duplicate": False, "order_id": order_id, "status": status, "reason": reason}

    def review_exception(self, order_id: str, decision: str, remark: str) -> dict:
        clean_remark = (remark or "").strip()
        if len(clean_remark) < 10:
            raise ValueError("REMARK_TOO_SHORT")
        order = self.orders[order_id]
        if order["status"] != "EXCEPTION_HOLD":
            raise ValueError("INVALID_STATE")
        if decision == "APPROVE":
            order["status"] = "READY_FOR_WMS"
        elif decision == "REJECT":
            order["status"] = "CANCELLED_REFUND_INITIATED" if order["payment_mode"] == "PREPAID" else "CANCELLED"
            order["refund_triggered"] = order["payment_mode"] == "PREPAID"
            self.release_lock(order["sku"], order["qty"])
        else:
            raise ValueError("UNKNOWN_DECISION")
        return order

    def calculate_gst_split(self, seller_state: str, ship_to_state: str, tax_amount: float) -> dict:
        if seller_state.strip().lower() == ship_to_state.strip().lower():
            half = round(tax_amount / 2.0, 2)
            return {"cgst": half, "sgst": round(tax_amount - half, 2), "igst": 0.0}
        return {"cgst": 0.0, "sgst": 0.0, "igst": round(tax_amount, 2)}

    def pack_order(self, order_id: str) -> str:
        order = self.orders[order_id]
        order["status"] = "PACKED"
        self.invoice_seq += 1
        inv = f"INV/FY26-27/{self.invoice_seq:06d}"
        order["invoice_no"] = inv
        return inv

    def self_cancel(self, order_id: str) -> dict:
        order = self.orders[order_id]
        if order["status"] in ("PACKED", "DISPATCHED", "DELIVERED"):
            raise ValueError("CANCELLATION_CUTOFF_PASSED")
        order["status"] = "CANCELLED_REFUND_INITIATED" if order["payment_mode"] == "PREPAID" else "CANCELLED"
        order["refund_triggered"] = order["payment_mode"] == "PREPAID"
        self.release_lock(order["sku"], order["qty"])
        return order
