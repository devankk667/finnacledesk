# Module 4: Code Generation Plan

## Step 1: Helper for vendor normalization
- [x] Add `_norm_vendor(vendor)` that lowercases and collapses whitespace: `" ".join(vendor.split()).lower()`
- [x] Add `_norm_date(date_text)` that parses "YYYY-MM-DD" into a `datetime.date` object

## Step 2: Build the duplicate lookup set
- [x] From `earlier_claims`, build `seen = {(_norm_vendor(c["vendor"]), _parse_date(c["expense_date"])) for c in earlier_claims}`
- [x] Build once, before the checks run, so each duplicate check is one set lookup

## Step 3: FIN-001 meal limit check
- [x] Look up `limit = rules["meal_limit"].get(claim["grade"])`
- [x] If the grade is missing from the card, the check fails with `checked` showing the amount and grade
- [x] If the limit exists, the check passes only when `amount <= limit`
- [x] Record `{"rule_id": "FIN-001", "name": "Meal limit by grade", "checked": ..., "passed": ...}`

## Step 4: FIN-003 deadline check
- [x] Parse the claim's `expense_date` to a date
- [x] Compute `age = (today - expense).days`
- [x] Passes when `age <= rules["max_age_days"]` (30 days passes, 31 fails)
- [x] Record `{"rule_id": "FIN-003", "name": "Claim age deadline", "checked": ..., "passed": ...}`

## Step 5: FIN-008 duplicate check
- [x] Key is `(_norm_vendor(claim["vendor"]), expense_date)`
- [x] Fails when the key is in `seen`
- [x] Record `{"rule_id": "FIN-008", "name": "Duplicate detection", "checked": ..., "passed": ...}`

## Step 6: Decision logic
- [x] If FIN-008 failed: `("refused", "FIN-008")`
- [x] Elif FIN-003 failed: `("refused", "FIN-003")`
- [x] Elif FIN-001 failed: `("manager_review", "")`
- [x] Else: `("approved", "AUTO-001")`
- [x] Return `{"decision": ..., "decided_by": ..., "checks": [three checks in order]}`

## Step 7: Run all tests
- [x] `uv run pytest tests/test_module4.py`
- [x] `uv run pytest`
- [x] `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
- [x] `uv run check.py`
- [x] Write the test report with real output
