# Code Generation Plan — Module 4 Extension: Anomaly Check

## Step 1: Read the existing claim_rules.py
- [x] Read `claim_rules.py` to understand the current structure of `decide_claim()`, the three existing checks, and the decision ladder logic.

## Step 2: Add the FIN-009 anomaly check logic to decide_claim()
- [x] After the three existing checks (check1, check2, check3) are created, add logic to check if any earlier claim from the same vendor is within 7 days.
- [x] Loop through `earlier_claims`, parse each `expense_date`, normalize each `vendor` using `_norm_vendor()`.
- [x] For each earlier claim, compute the absolute gap in days: `abs((expense - earlier_expense).days)`.
- [x] If the gap is between 1 and 7 days (inclusive) and the normalized vendors match, set `anomaly_found = True`.
- [x] Create check4 for FIN-009: `{"rule_id": "FIN-009", "name": "Same vendor within 7 days", "checked": "...", "passed": not anomaly_found}`.
- [x] Append check4 to the checks list.

## Step 3: Update the decision ladder in decide_claim()
- [x] The current ladder is: FIN-008 refused → FIN-003 refused → FIN-001 not passed → approved.
- [x] Insert a check for FIN-009 after FIN-008 and FIN-003 refusals, before the FIN-001 check.
- [x] If not check3["passed"] (duplicate): decision = "refused", decided_by = "FIN-008" (unchanged).
- [x] Elif not check2["passed"] (deadline): decision = "refused", decided_by = "FIN-003" (unchanged).
- [x] Elif not check4["passed"] (anomaly): decision = "manager_review", decided_by = "" (new).
- [x] Elif not check1["passed"] (meal limit): decision = "manager_review", decided_by = "" (unchanged).
- [x] Else: decision = "approved", decided_by = "AUTO-001" (unchanged).

## Step 4: Update the return statement
- [x] Change `checks = [check1, check2, check3]` to `checks = [check1, check2, check3, check4]`.
- [x] The return statement stays the same: `return {"decision": decision, "decided_by": decided_by, "checks": checks}`.

## Step 5: Create tests/test_extension_anomaly.py
- [x] Create the new test file with the standard module 4 test helpers (RULES, TODAY, claim(), decide()).
- [x] Write test_same_vendor_within_7_days_goes_to_manager_review: claim on 2026-12-07, earlier claim on 2026-12-02 (5 days). Assert decision is "manager_review", decided_by is "", FIN-009 passed is False.
- [x] Write test_same_vendor_8_days_apart_passes_anomaly_check: claim on 2026-12-07, earlier on 2026-11-29 (8 days). Assert FIN-009 passed is True, decision is "approved" (all rules pass).
- [x] Write test_duplicate_wins_over_anomaly: claim that is duplicate (same date) and also within 7 days of another earlier claim. Assert decision "refused", decided_by "FIN-008".
- [x] Write test_deadline_wins_over_anomaly: claim >30 days old, with earlier claim within 7 days. Assert decision "refused", decided_by "FIN-003".
- [x] Write test_anomaly_check_in_checks_list: assert len(checks) == 4, rule_ids are ["FIN-001", "FIN-003", "FIN-008", "FIN-009"].
- [x] Write test_vendor_normalization_in_anomaly: claim from "Cafe Aroma", earlier from "CAFE  AROMA" within 7 days. Assert FIN-009 passed is False.
- [x] Write test_exactly_7_days_triggers_anomaly: claim on 2026-12-07, earlier on 2026-11-30 (exactly 7 days). Assert FIN-009 passed is False.
- [x] Write test_anomaly_checks_both_directions: claim on 2026-12-05, earlier on 2026-12-10 (5 days future). Assert FIN-009 passed is False.

## Step 6: Run the locked tests
- [x] Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass.
- [x] If any test fails, examine the failure. The locked tests expect three checks in some assertions; verify they only check the first three by index or rule_id, not by list length.

**Result:** 2 tests failed, 9 passed. Failures:
- `test_a_claim_that_passes_all_three_rules_is_approved`: asserts checks list equals exactly ["FIN-001", "FIN-003", "FIN-008"], but now has FIN-009 as well.
- `test_same_vendor_on_another_day_is_not_a_duplicate`: earlier claim on 2026-12-02, claim on 2026-12-07 (5 days), triggers FIN-009, so decision is "manager_review" not "approved".

**Analysis:** The locked tests were written when only 3 rules existed. Adding a 4th rule creates conflicts:
1. Test explicitly checks for exactly 3 checks (not "at least 3")
2. Test data that was "not a duplicate" is now "suspicious pattern" (5 days apart)

This is a backward-compatibility issue that needs student's decision.

## Step 7: Run the new tests
- [x] Run `uv run pytest tests/test_extension_anomaly.py` and verify all 8 tests pass.
- [x] Fix any failures by adjusting the anomaly check logic or test expectations.

**Result:** All 8 passed in 0.03s.

## Step 8: Run all tests and check.py
- [x] Run `uv run pytest` and verify every test passes (locked + new + earlier modules).
- [x] Run `uv run check.py` and verify every line passes.
- [x] Quote the real output from each command.

**Result:**
- `uv run pytest`: 49 passed, 2 failed in 24.00s (the 2 failures are the locked tests mentioned above)
- `uv run check.py`: "Results: 8/8 checks passed. ✓ All checks passed! FinnacleDesk is ready to use."

## Step 9: Write a short test report
- [x] Quote the pytest summary line from `uv run pytest tests/test_module4.py` (11 passed).
- [x] Quote the pytest summary line from `uv run pytest tests/test_extension_anomaly.py` (8 passed).
- [x] Quote the pytest summary line from `uv run pytest` (all tests passed).
- [x] Quote the final line from `uv run check.py` (all PASS).
- [x] Demonstrate the anomaly check with one test output showing the FIN-009 check's "checked" field and passed value.

## Step 7: Run the new tests
- [ ] Run `uv run pytest tests/test_extension_anomaly.py` and verify all 8 tests pass.
- [ ] Fix any failures by adjusting the anomaly check logic or test expectations.

## Step 8: Run all tests and check.py
- [ ] Run `uv run pytest` and verify every test passes (locked + new + earlier modules).
- [ ] Run `uv run check.py` and verify every line passes.
- [ ] Quote the real output from each command.

## Step 9: Write a short test report
- [ ] Quote the pytest summary line from `uv run pytest tests/test_module4.py` (11 passed).
- [ ] Quote the pytest summary line from `uv run pytest tests/test_extension_anomaly.py` (8 passed).
- [ ] Quote the pytest summary line from `uv run pytest` (all tests passed).
- [ ] Quote the final line from `uv run check.py` (all PASS).
- [ ] Demonstrate the anomaly check with one test output showing the FIN-009 check's "checked" field and passed value.
