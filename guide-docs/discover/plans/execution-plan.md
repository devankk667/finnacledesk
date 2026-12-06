# Execution Plan — Module 4 Extension: Anomaly Check

## Files to change

### 1. `claim_rules.py` (modify)
Add the FIN-009 anomaly check to the existing `decide_claim()` function. The function already has three checks (FIN-001, FIN-003, FIN-008) and a decision ladder. I'll add:

- A helper function or inline logic to check if any earlier claim from the same vendor is within 7 days of this claim's expense_date
- A fourth check dictionary for FIN-009, added to the checks list after the existing three
- Updated decision ladder logic: after checking for FIN-008 and FIN-003 refusals, check if FIN-009 failed; if so, send to manager_review before checking FIN-001

The existing `_norm_vendor()` and `_parse_date()` helper functions will be reused.

### 2. `tests/test_extension_anomaly.py` (create)
A new test file for the anomaly check, separate from the locked `tests/test_module4.py`. Tests will include:

- Same vendor within 7 days (1, 3, 5, 7 days): FIN-009 fails, decision is manager_review
- Same vendor 8 days or more apart: FIN-009 passes, original three rules decide
- Duplicate (FIN-008) wins over anomaly: decision stays refused with decided_by FIN-008
- Late claim (FIN-003) wins over anomaly: decision stays refused with decided_by FIN-003
- Anomaly check is recorded in checks list with correct structure
- Multiple earlier claims from same vendor, some within 7 days: FIN-009 fails
- Vendor normalization works: "Cafe Aroma" matches "CAFE  AROMA"

## Tests to write

1. **test_same_vendor_within_7_days_goes_to_manager_review**: Claim from "Cafe Aroma" on 2026-12-07, earlier claim from same vendor on 2026-12-02 (5 days). Assert decision is "manager_review", decided_by is "", FIN-009 passed is False.

2. **test_same_vendor_8_days_apart_passes_anomaly_check**: Claim on 2026-12-07, earlier claim on 2026-11-29 (8 days). Assert FIN-009 passed is True, decision follows original rules (approved if all pass).

3. **test_duplicate_wins_over_anomaly**: Claim that is both a duplicate (same vendor, same date) and within 7 days of another claim. Assert decision is "refused", decided_by is "FIN-008".

4. **test_deadline_wins_over_anomaly**: Claim that is both late (>30 days) and within 7 days of an earlier claim. Assert decision is "refused", decided_by is "FIN-003".

5. **test_anomaly_check_in_checks_list**: Every result includes four checks with rule_id FIN-001, FIN-003, FIN-008, FIN-009, in that order.

6. **test_vendor_normalization_in_anomaly**: Claim from "Cafe Aroma", earlier from "CAFE  AROMA" within 7 days. Assert FIN-009 fails (vendors match).

7. **test_exactly_7_days_triggers_anomaly**: Claim on 2026-12-07, earlier on 2026-11-30 (exactly 7 days). Assert FIN-009 fails.

8. **test_anomaly_checks_both_directions**: Claim on 2026-12-05, earlier claim on 2026-12-10 (5 days in the future). Assert FIN-009 fails (window is symmetric).

## Tests to run

- `uv run pytest tests/test_module4.py` — must pass all 11 locked tests
- `uv run pytest tests/test_extension_anomaly.py` — must pass all new tests
- `uv run pytest` — must pass all tests in the project
- `uv run check.py` — must pass every line

## What will not be done

- No changes to `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, or any other file
- No changes to the locked test file `tests/test_module4.py`
- No new rule IDs beyond FIN-009 (this extension adds exactly one rule)
- No changes to the rule card CSV or handbook (FIN-009 is code-only for this extension)
- No integration with the chat page or receipt flow (the anomaly check runs inside decide_claim(), which is already called by claim_decision.decide())
