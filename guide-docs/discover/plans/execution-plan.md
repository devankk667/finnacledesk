# Module 4: Execution Plan

## Files to change

### 1. `claim_rules.py`
Replace the `raise NotImplementedError` with the implementation of `decide_claim()`. This is the only file that changes.

**What it will do:**
- Parse the expense_date string to a datetime.date object
- Build a set of (normalized_vendor, expense_date) pairs from earlier_claims for O(1) duplicate lookup
- Check FIN-001: look up the grade in rules["meal_limit"], compare amount to the limit
- Check FIN-003: calculate days between expense_date and today, compare to rules["max_age_days"]
- Check FIN-008: normalize the current vendor and check if (vendor, date) is in the earlier claims set
- Determine decision and decided_by based on which checks passed
- Return the result dict with decision, decided_by, and the list of three check dicts

## Tests to run

### 1. `uv run pytest tests/test_module4.py`
The locked tests for this module. All 11 tests must pass:
- Approval when all three rules pass
- Exactly at limit passes, one rupee over goes to manager review
- Limits depend on grade
- Unknown grade goes to manager review
- 30 days old passes, 31 days old is refused
- Duplicate detection with case-insensitive and space-normalized vendor matching
- Same vendor on different date is not a duplicate
- Duplicate wins over deadline when both fail
- Each check has "checked" and "passed" fields

### 2. `uv run pytest`
All tests including earlier modules (Module 1, 2, 3a, 3b) must still pass.

### 3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
Integration test: file a receipt through the chat interface and verify it shows "Approved automatically (AUTO-001)".

### 4. `uv run check.py`
All style, type and security checks must pass.

## What we will not do

- Change any given files (`claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`)
- Change the locked test file `tests/test_module4.py`
- Add validation for the claim input structure (the tests and calling code guarantee the shape)
- Add logging or error messages (this is a pure function that returns structured results)
- Handle time zones or non-date formats (expense_date is always "YYYY-MM-DD", today is already a date object)
