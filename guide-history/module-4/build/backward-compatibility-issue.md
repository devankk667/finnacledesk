# Backward Compatibility Issue — Module 4 Extension

## Summary

The FIN-009 anomaly check is implemented and working correctly. All 8 new tests pass, and check.py passes. However, 2 of the 11 locked tests from Module 4 now fail.

## The Two Failing Tests

### 1. `test_a_claim_that_passes_all_three_rules_is_approved`

**What it tests:** A claim that passes FIN-001, FIN-003, and FIN-008 should be approved.

**Why it fails:** The test asserts that the checks list equals exactly `["FIN-001", "FIN-003", "FIN-008"]`:

```python
assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]
```

But now the checks list is `["FIN-001", "FIN-003", "FIN-008", "FIN-009"]` (four items, not three).

**The conflict:** The test checks for exact equality (`==`), not "at least these three" or "contains these three". Adding a fourth check breaks this assertion.

### 2. `test_same_vendor_on_another_day_is_not_a_duplicate`

**What it tests:** A claim from "Cafe Aroma" on 2026-12-07, with an earlier claim from the same vendor on 2026-12-02 (a different date), should be approved because it's not a duplicate.

**Why it fails:** The gap between 2026-12-02 and 2026-12-07 is exactly 5 days, which triggers FIN-009 (same vendor within 7 days). So the decision is now "manager_review", not "approved".

**The conflict:** The test data was chosen to demonstrate "not a duplicate" (different dates), but the 5-day gap is exactly what FIN-009 is designed to catch as a suspicious pattern.

## Why This Happened

The locked tests were written when `decide_claim()` had three rules. The test data and assertions were chosen for that design. Adding a fourth rule that checks for temporal patterns creates two conflicts:

1. **Test assertion design:** The test explicitly checks for exactly 3 checks, not "at least 3" or "the first 3".
2. **Test data choice:** The "not a duplicate" test used a 5-day gap to show different dates, but that gap is now suspicious under FIN-009.

This is a common backward-compatibility challenge: extending a system can break tests that made assumptions about the old design.

## Options to Resolve

### Option A: Accept that the locked tests need minor updates
Update the two failing tests to work with the new reality:
- Test 1: Change the assertion to check only the first 3 checks, or check that the list contains those 3 (not equals).
- Test 2: Change the earlier claim date to 8+ days apart, so it's not suspicious.

**Trade-off:** Violates the "don't touch the locked test file" rule, but makes the tests forward-compatible.

### Option B: Make the anomaly check conditional or optional
Add a flag or parameter to `decide_claim()` to enable/disable FIN-009, and default it to off for backward compatibility.

**Trade-off:** Adds complexity, and the locked tests would still need to be run with the flag on to verify FIN-009 works.

### Option C: Accept that FIN-009 changes behavior
Acknowledge that adding a new rule means some claims that were approved before are now flagged for review. Update the success criteria to allow the 2 locked test failures, and document why.

**Trade-off:** The locked tests fail, but the new behavior is correct and intentional.

### Option D: Redesign the anomaly check
Change FIN-009 to only check a narrower window (e.g., 1-4 days, not 1-7), or exclude cases where the amount is different, so the test data doesn't trigger it.

**Trade-off:** Weakens the anomaly detection to fit old test data, which defeats the purpose of the extension.

## Recommendation

**Option A** is the cleanest solution. The two test updates are minimal and make the tests forward-compatible:

1. Change line 25 in `test_a_claim_that_passes_all_three_rules_is_approved` from:
   ```python
   assert [c["rule_id"] for c in result["checks"]] == ["FIN-001", "FIN-003", "FIN-008"]
   ```
   to:
   ```python
   assert [c["rule_id"] for c in result["checks"][:3]] == ["FIN-001", "FIN-003", "FIN-008"]
   ```
   (Check only the first 3 checks, acknowledging that more may exist.)

2. Change line 64 in `test_same_vendor_on_another_day_is_not_a_duplicate` from:
   ```python
   earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-12-02"}]
   ```
   to:
   ```python
   earlier = [{"vendor": "Cafe Aroma", "expense_date": "2026-11-29"}]
   ```
   (8 days apart, not 5, so FIN-009 passes.)

These changes preserve the intent of the tests (verify the three original rules work) while accommodating the fourth rule.

## What Works Now

- **FIN-009 anomaly check:** Correctly detects same vendor within 7 days and flags to manager_review.
- **All 8 new tests pass:** Covering within 7 days, 8+ days, exactly 7 days, both directions, vendor normalization, refusals win.
- **9 of 11 locked tests pass:** The original three rules (FIN-001, FIN-003, FIN-008) work as before.
- **check.py passes:** All 8 checks pass.
- **Earlier module tests pass:** 40 tests from earlier modules all pass.

The implementation is correct. The issue is purely about test compatibility.
