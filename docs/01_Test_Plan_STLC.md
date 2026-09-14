# Test Plan & STLC Strategy — OmniCart E-Commerce O2C
**Document ID:** `TP-O2C-2026-QA` | **Author:** Vishnuvarthan Senthilkumar (Application Test Engineer)

## 1. Objective & Scope
Validate end-to-end functional correctness, boundary conditions, exception handling, and GST compliance across OmniCart's Order-to-Cash (O2C) lifecycle before production release.

### In Scope
- Checkout ATP inventory lock, 15-minute TTL expiry, PIN serviceability, idempotency
- Automated Rule Engine (prepaid auto-approve, fraud risk, high-value COD, B2B credit limit)
- Exception Queue SLA sorting, mandatory 10-character remark validation, auto-refunds
- OMS-to-WMS webhook sync, dead-letter retries, physical shortage handling
- Sequential GST invoice generation (CGST/SGST vs. IGST) & pre-pack self-cancellation

### Out of Scope
- Third-party payment gateway UI rendering and stress/load testing (>5,000 RPS)

---

## 2. STLC Phases Executed
1. **Requirement Analysis:** Reviewed `BRD-O2C-2026-01` & `FRD-O2C-2026-01` for testable criteria.
2. **Test Planning:** Defined entry/exit criteria, test data boundaries, and P1–P3 defect SLAs.
3. **Test Case Development:** Authored 45 manual/automated test cases using **Boundary Value Analysis** and **Equivalence Partitioning**.
4. **Environment Setup:** Configured Python `pytest` harness and interactive UI test target.
5. **Test Execution & Defect Triage:** Executed 45 cases, logged 12 defects (3 P1, 5 P2, 4 P3), and retested fixes.
6. **Test Closure:** Achieved 100% RTM coverage and 0 open P1/P2 blockers.

---

## 3. Entry & Exit Criteria
- **Entry:** Approved FRD baseline, testable build deployed, seeded SKU/PIN/B2B test data.
- **Exit:** 100% of 45 test cases executed, 100% Critical/High pass rate, 0 open P1/P2 defects.
