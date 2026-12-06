# Requirements — Module 4 Extension: Anomaly Check

## Goal

Extend `decide_claim()` in `claim_rules.py` with one anomaly detection rule (FIN-009) that flags claims from the same vendor within 7 days as suspicious, sending them to manager_review for a person to investigate. The existing three rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicates) remain unchanged, and all locked tests continue to pass.

## Functional Requirements

### FR1: Detect same vendor within 7 days
For each claim, check if the employee has any earlier claim from the same vendor (normalized: lowercase, single spaces) with an expense_date within 7 days before or after this claim's expense_date. Count the absolute difference: `abs((expense_date - earlier_date).days)`. If the gap is 1–7 days, the anomaly check fails (suspicious pattern found). If the gap is 0 days, that's already caught by FIN-008 (duplicate). If the gap is 8 or more days, the anomaly check passes.

**Test:** A claim from "Cafe Aroma" on 2026-12-07, with an earlier claim from "CAFE AROMA" on 2026-12-02 (5 days earlier), fails the anomaly check. A claim from the same vendor on 2026-11-29 (8 days earlier) passes the anomaly check.

### FR2: Send suspicious claims to manager_review
If the anomaly check fails (a matching earlier claim is found within 7 days) and the claim has not already been refused by FIN-008 or FIN-003, change the decision from "approved" or "manager_review" to "manager_review", with decided_by set to "" (not "FIN-009", because manager_review never has a rule ID in decided_by).

**Test:** A claim that passes FIN-001, FIN-003 and FIN-008 but fails FIN-009 returns `{"decision": "manager_review", "decided_by": ""}`, not "approved".

### FR3: Refusals always win
If FIN-008 (duplicate) or FIN-003 (deadline) has already refused the claim, the anomaly check runs and is recorded in the checks list, but the decision stays "refused" with the original decided_by ("FIN-008" or "FIN-003"). The anomaly check never downgrades a refusal to manager_review.

**Test:** A claim that is both a duplicate (FIN-008) and has the same vendor within 7 days (FIN-009) returns `{"decision": "refused", "decided_by": "FIN-008"}`, with both checks recorded.

### FR4: Record the anomaly check in the checks list
Add a fourth check to the checks list, after FIN-001, FIN-003 and FIN-008: `{"rule_id": "FIN-009", "name": "Same vendor within 7 days", "checked": "...", "passed": True or False}`. The "checked" field says "Same vendor within 7 days: found" if passed is False, or "Same vendor within 7 days: not found" if passed is True.

**Test:** Every claim's result includes four checks: FIN-001, FIN-003, FIN-008, FIN-009, in that order. Each check has rule_id, name, checked, and passed.

### FR5: Keep decide_claim() pure
The anomaly check uses only the arguments already passed to `decide_claim()`: the claim's vendor and expense_date, and the earlier_claims list. No AI call, no file, no database, no clock. The function stays easy to test.

**Test:** Call `decide_claim()` directly in a test, passing a claim, rules, earlier_claims and today. The result includes the FIN-009 check without needing any external resource.

### FR6: Do not break locked tests
All 11 tests in `tests/test_module4.py` continue to pass. They test the original three rules and expect three checks in the result. Since the anomaly check is added as a fourth check, verify that the locked tests only examine the first three checks, or that adding a fourth check does not break them.

**Test:** `uv run pytest tests/test_module4.py` reports 11 passed, 0 failed.

## Guardrails

**G1: Never auto-approve a suspicious claim.** If FIN-009 fails (same vendor within 7 days), the decision must be "manager_review" or "refused", never "approved". The code ensures this by checking FIN-009 before the final approval decision.

**G2: Never lose a refusal.** If FIN-008 or FIN-003 refused the claim, that refusal stands, even if FIN-009 also fails. The decision ladder is: FIN-008 refusal → FIN-003 refusal → FIN-009 flags to manager_review → FIN-001 flags to manager_review → approval.

**G3: Vendor comparison matches FIN-008.** The anomaly check uses the same `_norm_vendor()` function as the duplicate rule, so "Cafe Aroma" and "CAFE  AROMA" are the same vendor. Any inconsistency would confuse the user.

**G4: Date comparison uses datetime.date.** The gap between two expense dates is computed as `abs((date1 - date2).days)`, never by comparing strings. This ensures "2026-12-07" and "2026-12-02" are correctly 5 days apart, not alphabetically compared.

**G5: The function signature does not change.** `decide_claim(claim, rules, earlier_claims, today)` keeps its existing contract. The result shape `{"decision": ..., "decided_by": ..., "checks": [...]}` stays the same, with one more check in the list.

## How Each Requirement Will Be Tested

- **FR1:** Write a pytest test that calls `decide_claim()` with a claim and an earlier_claims list containing one claim from the same vendor 5 days earlier. Assert that the FIN-009 check's passed field is False. Write a second test with an earlier claim 8 days earlier, and assert that FIN-009's passed is True.

- **FR2:** Write a test where all three original rules pass, but FIN-009 fails. Assert that the decision is "manager_review" and decided_by is "".

- **FR3:** Write a test where FIN-008 refuses the claim (duplicate) and FIN-009 also fails (same vendor within 7 days). Assert that the decision is "refused" and decided_by is "FIN-008".

- **FR4:** In every test, assert that the checks list has four entries, with rule_id values ["FIN-001", "FIN-003", "FIN-008", "FIN-009"], and that each check has the required keys.

- **FR5:** Every test calls `decide_claim()` directly, with no setup other than constructing the arguments. No pytest fixtures for files, database or clock.

- **FR6:** Run `uv run pytest tests/test_module4.py` after the code is written, and confirm that all 11 tests pass. If any test breaks, examine why (likely because it expects exactly 3 checks), and adjust only the new code, not the locked test file.
