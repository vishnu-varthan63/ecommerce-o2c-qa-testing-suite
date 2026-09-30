# Defect & Bug Triage Log (Bug Life Cycle)
**Total Defects Logged:** 12 (`3 P1 Blockers`, `5 P2 Majors`, `4 P3 Minors`) | **Open P1/P2:** 0

## Bug Life Cycle Followed
`New -> Assigned -> Open -> Fixed -> Retest -> Verified / Closed` *(or `Reopened` if retest fails)*

## Logged Defects

| Bug ID | Test Case | Summary | Severity | Priority | Status | Root Cause |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **BUG-01** | `TC-08` | Double-clicking Pay Now creates duplicate order without idempotency check | P1 (Blocker) | High | Closed | Missing unique constraint on `idempotency_key` |
| **BUG-02** | `TC-15` | High-value COD (`₹10,000` boundary) auto-approved instead of held | P1 (Blocker) | High | Closed | Rule used `> 10000` instead of `>= 10000` |
| **BUG-03** | `TC-34` | Interstate TN->KA shipment splits CGST/SGST instead of IGST | P1 (Blocker) | High | Closed | Case-sensitive state string comparison |
| **BUG-04** | `TC-05` | Expired 15-min lock does not release reserved stock back to ATP | P2 (Major) | High | Closed | Expiry worker skipped `ACTIVE` filter |
| **BUG-05** | `TC-19` | Exception Queue allows 9-char remark below 10-char boundary | P2 (Major) | Medium | Closed | Trim whitespace missing before length check |
| **BUG-06** | `TC-23` | Rejecting prepaid order fails to release inventory lock | P2 (Major) | High | Closed | Stock release omitted in rejection branch |
| **BUG-07** | `TC-29` | WMS 500 timeout triggers only 1 retry instead of 3 before DLQ | P2 (Major) | Medium | Closed | Loop exit condition off-by-one |
| **BUG-08** | `TC-41` | Cancel button remains active for 30s after order moves to `PACKED` | P2 (Major) | High | Closed | Portal cached stale order status |
| **BUG-09** | `TC-11` | Out-of-stock tooltip clips on 375px mobile viewport | P3 (Minor) | Low | Closed | Fixed CSS max-width |
| **BUG-10** | `TC-21` | Exception queue timestamp displays UTC instead of IST | P3 (Minor) | Low | Closed | Missing timezone formatter |
| **BUG-11** | `TC-36` | Invoice filename lacks hyphen formatting on FY prefix | P3 (Minor) | Low | Closed | Minor template formatting fix |
| **BUG-12** | `TC-44` | SLA summary export sorts regions alphabetically instead of breach count | P3 (Minor) | Low | Closed | Default sort key updated |
