"""45 Functional, Negative & Boundary Value Test Cases for OmniCart O2C."""

import pytest
from src.o2c_service import OrderSystem


@pytest.fixture
def sys_o2c():
    return OrderSystem()


# --- Module 1: Checkout, Inventory Lock, PIN & Idempotency (11 cases) ---
@pytest.mark.parametrize("qty,expected_ok,expected_atp", [
    (1, True, 4),
    (5, True, 0),   # Exact boundary ATP = 5
    (6, False, 5),  # Boundary ATP + 1
    (0, False, 5),  # Zero boundary
    (-2, False, 5), # Negative input
])
def test_inventory_lock_boundaries(sys_o2c, qty, expected_ok, expected_atp):
    ok, _ = sys_o2c.lock_stock("SKU-101", qty)
    assert ok is expected_ok
    assert sys_o2c.available_to_promise("SKU-101") == expected_atp


def test_out_of_stock_sku_blocked(sys_o2c):
    ok, msg = sys_o2c.lock_stock("SKU-102", 1)
    assert not ok and msg == "OUT_OF_STOCK"


def test_lock_expiry_restores_atp(sys_o2c):
    sys_o2c.lock_stock("SKU-101", 3)
    assert sys_o2c.available_to_promise("SKU-101") == 2
    sys_o2c.release_lock("SKU-101", 3)
    assert sys_o2c.available_to_promise("SKU-101") == 5


@pytest.mark.parametrize("pin,valid", [
    ("600001", True),
    ("560001", True),
    ("999999", False),
    ("60001", False),
    ("ABCDEF", False),
])
def test_pin_serviceability(sys_o2c, pin, valid):
    assert sys_o2c.is_pin_serviceable(pin) is valid


def test_idempotency_prevents_duplicate_order(sys_o2c):
    r1 = sys_o2c.submit_order("idem-1", "SKU-101", 2, "600001", "PREPAID", 5000, 10)
    r2 = sys_o2c.submit_order("idem-1", "SKU-101", 2, "600001", "PREPAID", 5000, 10)
    assert not r1["duplicate"] and r2["duplicate"]
    assert r1["order_id"] == r2["order_id"]
    assert sys_o2c.available_to_promise("SKU-101") == 3


# --- Module 2: Rule Engine & Exception Queue Boundaries (12 cases) ---
@pytest.mark.parametrize("mode,amount,fraud,credit,exp_status,exp_reason", [
    ("PREPAID", 4500, 12, None, "READY_FOR_WMS", None),
    ("PREPAID", 24999, 39, None, "READY_FOR_WMS", None),   # Upper boundary before hold
    ("PREPAID", 25000, 10, None, "EXCEPTION_HOLD", "HIGH_VALUE"),
    ("PREPAID", 3000, 40, None, "EXCEPTION_HOLD", "FRAUD_RISK"),  # Fraud boundary = 40
    ("PREPAID", 3000, 85, None, "EXCEPTION_HOLD", "FRAUD_RISK"),
    ("COD", 9999, 10, None, "EXCEPTION_HOLD", "HIGH_VALUE"),
    ("COD", 10000, 10, None, "EXCEPTION_HOLD", "HIGH_COD"),       # COD boundary = 10000
    ("PREPAID", 90000, 10, 80000, "EXCEPTION_HOLD", "CREDIT_LIMIT"),
    ("PREPAID", 80000, 10, 80000, "EXCEPTION_HOLD", "HIGH_VALUE"),
])
def test_rule_engine_matrix(sys_o2c, mode, amount, fraud, credit, exp_status, exp_reason):
    res = sys_o2c.submit_order("idem-rule", "SKU-101", 1, "600001", mode, amount, fraud, credit)
    assert res["status"] == exp_status
    assert res["reason"] == exp_reason


@pytest.mark.parametrize("remark", ["", "short", "123456789", "   spaces   "])
def test_exception_remark_below_10_chars_blocked(sys_o2c, remark):
    res = sys_o2c.submit_order("idem-rem", "SKU-101", 1, "600001", "PREPAID", 5000, 70)
    with pytest.raises(ValueError, match="REMARK_TOO_SHORT"):
        sys_o2c.review_exception(res["order_id"], "APPROVE", remark)


def test_exception_approve_exact_10_char_remark(sys_o2c):
    res = sys_o2c.submit_order("idem-ok", "SKU-101", 1, "600001", "PREPAID", 5000, 70)
    out = sys_o2c.review_exception(res["order_id"], "APPROVE", "1234567890")
    assert out["status"] == "READY_FOR_WMS"


def test_exception_reject_prepaid_triggers_refund_and_releases_stock(sys_o2c):
    res = sys_o2c.submit_order("idem-rej", "SKU-101", 2, "600001", "PREPAID", 5000, 75)
    out = sys_o2c.review_exception(res["order_id"], "REJECT", "Confirmed suspicious activity")
    assert out["status"] == "CANCELLED_REFUND_INITIATED"
    assert out["refund_triggered"] is True
    assert sys_o2c.available_to_promise("SKU-101") == 5


# --- Module 3: GST Invoice Numbering & Tax Splits (6 cases) ---
@pytest.mark.parametrize("seller,ship,tax,cgst,sgst,igst", [
    ("Tamil Nadu", "Tamil Nadu", 180.0, 90.0, 90.0, 0.0),
    ("tamil nadu", "Tamil Nadu ", 100.01, 50.01, 50.0, 0.0),
    ("Tamil Nadu", "Karnataka", 180.0, 0.0, 0.0, 180.0),
    ("Maharashtra", "Delhi", 360.0, 0.0, 0.0, 360.0),
])
def test_gst_intrastate_vs_interstate_split(sys_o2c, seller, ship, tax, cgst, sgst, igst):
    split = sys_o2c.calculate_gst_split(seller, ship, tax)
    assert split == {"cgst": cgst, "sgst": sgst, "igst": igst}


def test_sequential_gapless_gst_invoice_on_pack(sys_o2c):
    o1 = sys_o2c.submit_order("i1", "SKU-101", 1, "600001", "PREPAID", 2000, 5)["order_id"]
    o2 = sys_o2c.submit_order("i2", "SKU-101", 1, "600001", "PREPAID", 2000, 5)["order_id"]
    assert sys_o2c.pack_order(o1) == "INV/FY26-27/000001"
    assert sys_o2c.pack_order(o2) == "INV/FY26-27/000002"


def test_unserviceable_pin_raises_before_lock(sys_o2c):
    with pytest.raises(ValueError, match="UNSERVICEABLE_PIN"):
        sys_o2c.submit_order("i-pin", "SKU-101", 2, "999999", "PREPAID", 2000, 5)
    assert sys_o2c.available_to_promise("SKU-101") == 5


# --- Module 4: Pre-Pack Self-Cancellation & Edge Guards (8+ cases) ---
def test_self_cancel_before_pack_succeeds_and_refunds(sys_o2c):
    oid = sys_o2c.submit_order("i-c1", "SKU-101", 2, "600001", "PREPAID", 3000, 10)["order_id"]
    out = sys_o2c.self_cancel(oid)
    assert out["status"] == "CANCELLED_REFUND_INITIATED"
    assert out["refund_triggered"] is True
    assert sys_o2c.available_to_promise("SKU-101") == 5


def test_self_cancel_cod_does_not_trigger_refund(sys_o2c):
    oid = sys_o2c.submit_order("i-c2", "SKU-101", 1, "600001", "COD", 12000, 10)["order_id"]
    out = sys_o2c.self_cancel(oid)
    assert out["status"] == "CANCELLED"
    assert out["refund_triggered"] is False


def test_self_cancel_after_pack_blocked(sys_o2c):
    oid = sys_o2c.submit_order("i-c3", "SKU-101", 1, "600001", "PREPAID", 3000, 10)["order_id"]
    sys_o2c.pack_order(oid)
    with pytest.raises(ValueError, match="CANCELLATION_CUTOFF_PASSED"):
        sys_o2c.self_cancel(oid)


def test_double_review_raises_invalid_state(sys_o2c):
    oid = sys_o2c.submit_order("i-d1", "SKU-101", 1, "600001", "PREPAID", 5000, 75)["order_id"]
    sys_o2c.review_exception(oid, "APPROVE", "Verified customer identity")
    with pytest.raises(ValueError, match="INVALID_STATE"):
        sys_o2c.review_exception(oid, "REJECT", "Trying second decision")


@pytest.mark.parametrize("decision", ["HOLD", "CANCEL", ""])
def test_invalid_review_decision_rejected(sys_o2c, decision):
    oid = sys_o2c.submit_order("i-d2", "SKU-101", 1, "600001", "PREPAID", 5000, 75)["order_id"]
    with pytest.raises(ValueError, match="UNKNOWN_DECISION"):
        sys_o2c.review_exception(oid, decision, "Valid ten plus chars")
