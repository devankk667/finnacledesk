# Execution Plan — Module 5: Manager Approval Links

## Files to change

### 1. `links.py` (modify)
Implement the four empty functions:

- `sign(payload: str, key: bytes) -> str`: Compute HMAC-SHA256 of the payload (UTF-8 encoded) using the key, return as lowercase hex.
- `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`: Build the token as `claim_id.decision.expires_at.signature` where signature is `sign()` of the first three parts.
- `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`: Validate form, signature (using `hmac.compare_digest()`), and expiry. Return `(outcome, claim_id, decision)` with outcome in {"ok", "expired", "invalid"}.
- `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`: Execute one atomic UPDATE with WHERE status = 'manager_review'; return True if rowcount == 1.

## Tests to run

- `uv run pytest tests/test_module5.py` — must pass all 9 locked tests
- `uv run pytest` — must pass all tests in the project
- `uv run check.py` — must pass every line
- `uv run approvals.py list` — verify there is a waiting claim with Approve and Reject links (or file one if needed)
- `uv run approvals.py decide "<approve_link>"` — verify "Decision recorded: approved" and re-running shows "Decision already recorded"

## What will not be done

- No changes to `approvals.py`, `approval_pages.py`, or any other file
- No changes to test_module5.py (locked)
- No logging or printing of the secret key
- No transaction management inside `record_decision()` — `approvals.py` manages that
