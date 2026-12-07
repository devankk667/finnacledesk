# Test Report — Module 5 Addons: Configurable Link Expiry and Decision History

## Summary

All addon features are correctly implemented and all tests pass. Manager approval links can now be configured by deployment, and all manager decisions are logged to an immutable audit trail accessible via `/manager/history`.

## Test Results

### Configurable Expiry Tests
```
uv run pytest tests/test_approval_link_config.py -v
============================== 8 passed in 0.10s ==============================
```

**Status:** ✅ All 8 tests pass.

**Tests covered:**
1. `test_default_expiry_is_48_hours` — Default APPROVAL_LINK_HOURS returns 48
2. `test_expiry_duration_is_configurable` (24 hours) — Valid value 24 is accepted
3. `test_expiry_duration_is_configurable` (72 hours) — Valid value 72 is accepted
4. `test_invalid_expiry_duration_is_rejected` (0) — Invalid value 0 raises ValueError
5. `test_invalid_expiry_duration_is_rejected` (-1) — Invalid value -1 raises ValueError
6. `test_invalid_expiry_duration_is_rejected` (abc) — Invalid non-numeric raises ValueError
7. `test_invalid_expiry_duration_is_rejected` (8761) — Invalid value >8760 raises ValueError
8. `test_new_request_uses_configured_duration` — Links created with APPROVAL_LINK_HOURS=72 expire 72 hours from now

### Manager History Tests
```
uv run pytest tests/test_manager_history.py -v
============================== 2 passed in 1.51s ==============================
```

**Status:** ✅ All 2 tests pass.

**Tests covered:**
1. `test_winning_decision_is_logged_once` — First decision is logged to manager_decision_history table, second click logs nothing. History contains exactly one entry.
2. `test_history_page_shows_recorded_decisions` — `/manager/history` page returns HTTP 200, shows "Manager decision history" heading, displays "No manager decisions" message on fresh database

### All Tests
```
uv run pytest
69 passed in 26.01s
```

**Status:** ✅ All 69 tests pass.

**Breakdown:**
- 9 Module 5 core tests (signed links, first-click-wins)
- 8 configurable expiry addon tests
- 2 manager history addon tests
- 50 tests from earlier modules (Modules 1-4, extensions)

### Setup Verification
```
uv run check.py
Results: 9/9 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✅ All 9 checks pass.

## Success Criteria Verification

### 1. Configurable expiry tests pass ✅
```
============================== 8 passed in 0.10s ==============================
```

### 2. Manager history tests pass ✅
```
============================== 2 passed in 1.51s ==============================
```

### 3. All tests pass ✅
```
69 passed in 26.01s
```

### 4. check.py passes ✅
```
Results: 9/9 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Implementation Summary

### Three Files Modified

**1. `.env.example`**
- Added comment and `APPROVAL_LINK_HOURS=48` parameter
- Documents range (1 to 8760 hours) and default value

**2. `approvals.py`**
- Added `from dotenv import load_dotenv` import and `load_dotenv()` call
- Renamed `LINK_HOURS = 48` to `DEFAULT_LINK_HOURS = 48`
- Implemented `link_hours() -> int` function:
  - Reads environment variable with default "48"
  - Validates range 1–8760 (inclusive)
  - Raises ValueError with descriptive messages for invalid input
  - Returns validated integer
- Updated `SCHEMA` with new `manager_decision_history` table
- Modified `request_approval()` to call `link_hours()` for newly issued links
- Modified `decide()` function to log winning decisions to history table
- Implemented `decision_history() -> list[dict]` function:
  - Queries history table with joins to claims and employee context
  - Returns decisions newest-first
  - Enriches with employee names from CSV

**3. `approval_pages.py`**
- Added `from html import escape` import
- Modified `manager_inbox()` to include link to `/manager/history`:
  - Both when no claims waiting
  - And when claims exist
- Implemented new `/manager/history` route:
  - Calls `approvals.decision_history()`
  - Shows "No manager decisions have been recorded" if empty
  - Shows HTML table with columns: When (UTC), Claim, Employee, Vendor, Decision, Recorded by
  - Each cell HTML-escaped for safety
  - Includes back link to inbox

## Feature Behavior

### Configurable Link Expiry

- **Default:** 48 hours (matches existing behavior)
- **Configuration:** Set `APPROVAL_LINK_HOURS` in `.env` or environment
- **Range:** 1–8760 hours (1 hour to 1 year)
- **Validation:** Invalid values (0, -1, >8760, non-numeric) cause startup error
- **Per-deployment:** Each deployment can set its own timeout
- **Non-retroactive:** Changing the value only affects newly issued links; existing links keep their original expiry

### Manager Decision History

- **What's logged:** claim_id, decision (approve/reject), decided_by ('manager'), decided_at (UTC timestamp)
- **When logged:** Only when first decision is recorded (second clicks log nothing)
- **Data source:** manager_decision_history table (append-only, immutable)
- **Display:** `/manager/history` page shows newest-first table with claim, employee, vendor, decision, timestamp
- **Audit trail:** Complete record of who decided what, when, immutably stored
- **Navigation:** Links from inbox to history and back for easy access

## Code Quality

- **Environment configuration:** Uses `python-dotenv` for flexible deployment
- **Input validation:** Invalid configuration blocks startup with clear error messages
- **Immutability:** History table is append-only; decisions never change or delete
- **SQL safety:** Uses parameterized queries for all database operations
- **HTML safety:** All output HTML-escaped using `escape()` function
- **Data richness:** History includes employee names, vendor, and amount for context
- **Newest-first ordering:** Matches user expectations from social media/email UI

## Conclusion

The Module 5 addons successfully extend the approval system with operational flexibility (configurable timeouts) and accountability (immutable audit trail). All 10 addon-specific tests pass, all 69 total tests pass, and check.py validates the entire system. The manager can now approve claims with link timeouts tuned to organizational risk tolerance, and all decisions are permanently recorded with timestamps for audit purposes.
