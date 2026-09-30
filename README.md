# E-Commerce O2C Manual, UAT & Automated QA Suite

**Role:** Application Test Engineer (QA) | **Stack:** Manual QA (STLC, RTM, Defect Triage), Python `pytest`, Boundary Value & Negative Testing

---

## 1. Overview & QA Coverage
End-to-end verification suite for the OmniCart Order-to-Cash platform covering **45 Test Cases**, **12 logged defects** (`3 P1`, `5 P2`, `4 P3`), **100% RTM coverage**, and automated `pytest` assertions validating inventory locks, rule-engine boundaries, GST tax splits, and pre-pack cancellation cutoffs.

![O2C QA Coverage and Defect Triage](./charts/qa_o2c_test_coverage.png)

---

## 2. Repository Artifacts
| Artifact | Description | Link |
| :--- | :--- | :--- |
| **Test Plan & STLC** | Scope, STLC phases, entry/exit criteria | [01_Test_Plan_STLC.md](./docs/01_Test_Plan_STLC.md) |
| **Test Case Matrix CSV** | Positive, negative, and boundary value test cases | [test_cases_o2c.csv](./docs/test_cases_o2c.csv) |
| **Defect & Bug Log** | 12 Jira-style defects with Severity vs. Priority & Bug Life Cycle | [03_Defect_Bug_Log_Jira.md](./docs/03_Defect_Bug_Log_Jira.md) |
| **System Under Test** | Order-to-Cash Python module under test | [o2c_service.py](./src/o2c_service.py) |
| **Automated Pytest Suite** | Runnable unit, negative & boundary value tests (`pytest`) | [test_o2c_suite.py](./tests/test_o2c_suite.py) |

## 3. Run Locally
```bash
pytest -v
```
