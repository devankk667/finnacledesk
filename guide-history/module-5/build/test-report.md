# Test Report — Module 5: Manager Approval Links

## Summary

All tests pass. The four functions in `links.py` are correctly implemented with HMAC-SHA256 signatures and atomic "first click wins" protection.

## Test Results

### Locked Tests (Module 5)
```
uv run pytest tests/test_module5.py -v
============================= 9 passed in 0.05s ==============================
```

**Status:** ✅ All 9 locked tests pass.

**Tests covered:**
1. `test_the_signature_is_hmac_sha256_in_hex` — Signature is lowercase hex, matches expected value, changes with payload or key
2. `test_a_good_link_works` — Valid token passes check_token with outcome "ok"
3. `test_a_changed_letter_is_refused` — Changing claim_id, decision, expiry, or signature breaks the token
4. `test_a_link_signed_with_another_key_is_refused` — Wrong key invalidates the signature
5. `test_a_badly_formed_token_is_refused` — Malformed tokens (wrong parts, bad claim_id format, etc.) return "invalid"
6. `test_an_expired_link_is_refused` — Links with `now >= expiry` return "expired"
7. `test_the_first_click_records_the_decision` — First call to record_decision returns True and changes status
8. `test_a_second_click_changes_nothing` — Second call returns False and status unchanged
9. `test_a_claim_that_is_not_waiting_is_never_changed` — Claim with status != 'manager_review' cannot be changed

### All Tests
```
uv run pytest
59 passed in 27.19s
```

**Status:** ✅ All 59 tests pass (9 locked + 50 from earlier modules).

### Setup Verification
```
uv run check.py
Results: 9/9 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✅ All 9 checks pass (including new check: `data/approval.key` is in .gitignore).

## Success Criteria Verification

### 1. Locked tests pass ✅
```
============================= 9 passed in 0.05s ==============================
```

### 2. All tests pass ✅
```
59 passed in 27.19s
```

### 3. Approval links work ✅
```
uv run approvals.py list
2 claim(s) waiting for the manager:
EXP-0035  Rohan Gupta (E012)
  GRAND MERIDIAN BANQUETS, 2026-12-06, ₹48,000, other
  Approve: http://127.0.0.1:8000/approve?t=EXP-0035.approve.1796791324.e089a4ee98b058647c801b72206ddf4f494704597f4fc270e91104fae7d48571
  Reject:  http://127.0.0.1:8000/approve?t=EXP-0035.reject.1796791324.20f105b50d101d3406fcd83bac0173f03a26c84f323f25da2bde8b37e545b47c
EXP-0037  Rohan Gupta (E012)
  CAFE AROMA, 2026-12-07, ₹1,240, meal
  Failed: FIN-009 Same vendor within 7 days
  Approve: http://127.0.0.1:8000/approve?t=EXP-0037.approve.1796791324.a594044ce7072d934e1cdd00cfa33246cd2997c94816c92d2afb80a7c8caa631
  Reject:  http://127.0.0.1:8000/approve?t=EXP-0037.reject.1796791324.999605d64c6f002e9637e33887d407726e1857c338a4803b712470b8c7c73e15
```

**Result:** Two claims waiting with valid Approve and Reject links (each with a unique HMAC-SHA256 signature).

### 4. First click wins (atomic, idempotent) ✅

**First click (Approve):**
```
uv run approvals.py decide "http://127.0.0.1:8000/approve?t=EXP-0035.approve.1796791324.e089a4ee98b058647c801b72206ddf4f494704597f4fc270e91104fae7d48571"
Decision recorded: approved
```

**Second click (same link):**
```
uv run approvals.py decide "http://127.0.0.1:8000/approve?t=EXP-0035.approve.1796791324.e089a4ee98b058647c801b72206ddf4f494704597f4fc270e91104fae7d48571"
Decision already recorded: approved. Nothing was changed.
```

**Result:** First click records the decision. Second click on the same link does nothing, confirming "first click wins".

### 5. check.py passes ✅
```
Results: 9/9 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

## Implementation Summary

### Four Functions Implemented

**1. `sign(payload: str, key: bytes) -> str`**
- Computes HMAC-SHA256 of UTF-8 payload using the secret key
- Returns 64 lowercase hexadecimal characters
- Used to sign tokens and verify their authenticity

**2. `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`**
- Creates token form: `claim_id.decision.expires_at.signature`
- Signature covers all three parts, preventing alteration
- Each token is unique (different claim_id, decision, or expiry produces different signature)

**3. `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`**
- Validates token form (regex patterns for claim_id, decision, expiry, signature)
- Verifies signature using `hmac.compare_digest()` (timing-safe comparison)
- Checks expiry: returns "expired" if `now >= expires_at`, "ok" if valid, "invalid" if any check fails
- Returns `(outcome, claim_id, decision)` tuple

**4. `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`**
- Atomic UPDATE with WHERE clause: `WHERE claim_id = ? AND status = 'manager_review'`
- Sets status to `new_status` and decided_by to `'manager'`
- Returns True if rowcount == 1 (first click), False if rowcount == 0 (already decided)
- Does not commit (transaction managed by caller)

### Security Properties

**Link Integrity:**
- HMAC-SHA256 signature prevents forgery
- Changing claim_id, decision, or expiry breaks the signature
- Only the desk (with the secret key) can create valid links

**Timing Safety:**
- Uses `hmac.compare_digest()` instead of `==` for signature comparison
- Takes constant time regardless of where the signature differs
- Prevents attackers from using rejection time to guess signature characters

**First Click Atomicity:**
- Single UPDATE with WHERE clause ensures only one click can change status
- Rowcount reveals whether this click was first (1) or already decided (0)
- Race-condition safe: two simultaneous clicks cannot both pass the WHERE clause

## Conclusion

All four functions are correctly implemented and all success criteria are met. The manager's approval links are cryptographically signed and tamper-proof, and only the first decision on each link takes effect. This ensures the manager stays in charge of approval decisions—no forging, no double-submissions, no accidents.
